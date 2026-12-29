"""Pruebas de endpoints de Pacientes, Antecedentes y Expediente Clínico."""

from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import jwt
import pytest
from fastapi.testclient import TestClient

from app.compartido.config import Configuracion, obtener_configuracion
from app.compartido.ids import ConsultaId, MedicoId, PacienteId
from app.contextos.pacientes_agenda.api.rutas import obtener_servicio_pacientes
from app.contextos.pacientes_agenda.aplicacion.servicios import ServicioPacientes
from app.contextos.pacientes_agenda.dominio.antecedente import Antecedente
from app.contextos.pacientes_agenda.dominio.expediente import ConsultaExpediente
from app.contextos.pacientes_agenda.dominio.paciente import Paciente
from app.main import app

SECRETO_TEST = "secreto-super-seguro-solo-para-tests-vitalia-32b"


class _RepoPacientesMemoria:
    def __init__(self) -> None:
        self._items: dict[UUID, Paciente] = {}
        self._seq = 0

    def obtener_por_id(self, medico_id: MedicoId, paciente_id: PacienteId) -> Paciente | None:
        pac = self._items.get(paciente_id)
        if pac is None or pac.medico_id != medico_id:
            return None
        return pac

    def listar(self, medico_id: MedicoId, busqueda: str | None = None) -> list[Paciente]:
        propios = [p for p in self._items.values() if p.medico_id == medico_id]
        if busqueda and busqueda.strip():
            termino = busqueda.strip().lower()
            propios = [
                p
                for p in propios
                if termino in p.nombres.lower()
                or termino in p.cedula.lower()
                or (p.numero_hc and termino in p.numero_hc.lower())
            ]
        return sorted(propios, key=lambda p: p.nombres)

    def existe_cedula(
        self,
        medico_id: MedicoId,
        cedula: str,
        excluir_paciente_id: PacienteId | None = None,
    ) -> bool:
        return any(
            p.medico_id == medico_id and p.cedula == cedula and p.id != excluir_paciente_id
            for p in self._items.values()
        )

    def guardar(self, paciente: Paciente) -> Paciente:
        if paciente.numero_hc is None:
            self._seq += 1
            paciente.numero_hc = f"HC-{self._seq:04d}"
        self._items[paciente.id] = paciente
        return paciente


class _RepoAntecedentesMemoria:
    def __init__(self) -> None:
        self._items: list[Antecedente] = []

    def listar_por_paciente(
        self,
        medico_id: MedicoId,
        paciente_id: PacienteId,
        solo_activos: bool = True,
    ) -> list[Antecedente]:
        return [
            a
            for a in self._items
            if a.medico_id == medico_id
            and a.paciente_id == paciente_id
            and (not solo_activos or a.activo)
        ]

    def crear(self, antecedente: Antecedente) -> Antecedente:
        self._items.append(antecedente)
        return antecedente

    def desactivar(
        self,
        medico_id: MedicoId,
        paciente_id: PacienteId,
        antecedente_id: UUID,
    ) -> bool:
        for item in self._items:
            if (
                item.id == antecedente_id
                and item.paciente_id == paciente_id
                and item.medico_id == medico_id
                and item.activo
            ):
                item.activo = False
                return True
        return False


class _LectorHistorialFalso:
    def __init__(self) -> None:
        self.consultas: dict[tuple[UUID, UUID], list[ConsultaExpediente]] = {}

    def listar_consultas_guardadas(
        self,
        medico_id: MedicoId,
        paciente_id: PacienteId,
    ) -> list[ConsultaExpediente]:
        return list(self.consultas.get((medico_id, paciente_id), []))


def _jwt_valido(medico_id: UUID) -> str:
    payload = {
        "sub": str(medico_id),
        "email": "maria.quishpe@vitalia.ec",
        "aud": "authenticated",
        "exp": datetime.now(UTC) + timedelta(minutes=30),
    }
    return jwt.encode(payload, SECRETO_TEST, algorithm="HS256")


@pytest.fixture
def entorno_pacientes(
    monkeypatch: pytest.MonkeyPatch,
) -> Iterator[tuple[TestClient, _LectorHistorialFalso]]:
    obtener_configuracion.cache_clear()
    monkeypatch.setattr(
        "app.compartido.auth.obtener_configuracion",
        lambda: Configuracion(supabase_jwt_secret=SECRETO_TEST),
    )
    repo_pac = _RepoPacientesMemoria()
    repo_ant = _RepoAntecedentesMemoria()
    lector = _LectorHistorialFalso()

    app.dependency_overrides[obtener_servicio_pacientes] = lambda: ServicioPacientes(
        repo_pacientes=repo_pac,
        repo_antecedentes=repo_ant,
        lector_historial=lector,
    )
    try:
        yield TestClient(app), lector
    finally:
        app.dependency_overrides.clear()


def test_crud_paciente_y_reglas_consentimiento_y_duplicado(
    entorno_pacientes: tuple[TestClient, _LectorHistorialFalso],
) -> None:
    client, _ = entorno_pacientes
    medico_a = uuid4()
    medico_b = uuid4()
    headers_a = {"Authorization": f"Bearer {_jwt_valido(medico_a)}"}
    headers_b = {"Authorization": f"Bearer {_jwt_valido(medico_b)}"}

    base = {
        "nombres": "Rosa María Farinango",
        "cedula": "1709123457",
        "fecha_nacimiento": "1978-05-14",
        "sexo": "femenino",
        "idioma": "kichwa",
        "peso_kg": 62.5,
        "talla_m": 1.54,
        "consentimiento_audio": True,
    }

    sin_consent = client.post(
        "/pacientes", headers=headers_a, json={**base, "consentimiento_audio": False}
    )
    assert sin_consent.status_code == 422
    assert sin_consent.json()["error"]["codigo"] == "consentimiento_audio_requerido"

    creado = client.post("/pacientes", headers=headers_a, json=base)
    assert creado.status_code == 201
    datos = creado.json()
    assert datos["numero_hc"] == "HC-0001"
    paciente_id = datos["id"]

    duplicado = client.post("/pacientes", headers=headers_a, json=base)
    assert duplicado.status_code == 409

    otro_medico = client.post("/pacientes", headers=headers_b, json=base)
    assert otro_medico.status_code == 201

    assert client.get(f"/pacientes/{paciente_id}", headers=headers_b).status_code == 404

    busqueda = client.get("/pacientes", headers=headers_a, params={"q": "Farinango"})
    assert busqueda.status_code == 200
    assert len(busqueda.json()) == 1

    editado = client.put(
        f"/pacientes/{paciente_id}",
        headers=headers_a,
        json={
            "nombres": "Rosa Farinango Morales",
            "cedula": "1709123457",
            "fecha_nacimiento": "1978-05-14",
            "sexo": "femenino",
            "idioma": "kichwa",
            "peso_kg": 63.0,
            "talla_m": 1.54,
        },
    )
    assert editado.status_code == 200
    assert editado.json()["nombres"] == "Rosa Farinango Morales"


def test_antecedentes_y_expediente_consolidado(
    entorno_pacientes: tuple[TestClient, _LectorHistorialFalso],
) -> None:
    client, lector = entorno_pacientes
    medico_id = uuid4()
    headers = {"Authorization": f"Bearer {_jwt_valido(medico_id)}"}

    creado = client.post(
        "/pacientes",
        headers=headers,
        json={
            "nombres": "Juan Carlos Quilumba",
            "cedula": "1714567896",
            "fecha_nacimiento": "1965-11-02",
            "sexo": "masculino",
            "idioma": "espanol",
            "consentimiento_audio": True,
        },
    )
    paciente_id = creado.json()["id"]

    ant1 = client.post(
        f"/pacientes/{paciente_id}/antecedentes",
        headers=headers,
        json={"tipo": "alergia", "descripcion": "Penicilina", "severidad": "grave"},
    )
    assert ant1.status_code == 201
    ant1_id = ant1.json()["id"]

    ant2 = client.post(
        f"/pacientes/{paciente_id}/antecedentes",
        headers=headers,
        json={"tipo": "enfermedad_cronica", "descripcion": "Hipertensión", "severidad": "moderada"},
    )
    assert ant2.status_code == 201

    desact = client.delete(f"/pacientes/{paciente_id}/antecedentes/{ant1_id}", headers=headers)
    assert desact.status_code == 204

    lector.consultas[(medico_id, UUID(paciente_id))] = [
        ConsultaExpediente(
            consulta_id=ConsultaId(uuid4()),
            estado="guardada",
            modo="mismo_idioma",
            programada_para=datetime.now(UTC) - timedelta(days=1),
            guardada_en=datetime.now(UTC) - timedelta(days=1),
            motivo_sintomas="Control de presión",
            diagnostico="Hipertensión esencial",
            diagnostico_cie10="I10",
            indicaciones="Continuar Losartán 50 mg",
        )
    ]

    expediente = client.get(f"/pacientes/{paciente_id}/expediente", headers=headers)
    assert expediente.status_code == 200
    cuerpo = expediente.json()
    assert cuerpo["paciente"]["cedula"] == "1714567896"
    assert len(cuerpo["antecedentes"]) == 1
    assert cuerpo["antecedentes"][0]["descripcion"] == "Hipertensión"
    assert len(cuerpo["consultas"]) == 1
    assert cuerpo["consultas"][0]["diagnostico_cie10"] == "I10"
