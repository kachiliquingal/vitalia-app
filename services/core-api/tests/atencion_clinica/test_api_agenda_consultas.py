"""Pruebas de endpoints GET /cuota, GET /agenda y ciclo de vida en /consultas."""

from collections.abc import Iterator
from datetime import UTC, date, datetime, timedelta
from uuid import UUID, uuid4

import jwt
import pytest
from fastapi.testclient import TestClient

from app.compartido.config import Configuracion, obtener_configuracion
from app.compartido.ids import ConsultaId, MedicoId, PacienteId
from app.compartido.tiempo import ZONA_ECUADOR, medianoche_siguiente_ecuador
from app.contextos.atencion_clinica.api.rutas import obtener_servicio_atencion
from app.contextos.atencion_clinica.aplicacion.servicios import ServicioAtencionClinica
from app.contextos.atencion_clinica.dominio.consulta import Consulta, EstadoConsulta
from app.contextos.atencion_clinica.dominio.puertos import (
    DatosPacienteConsulta,
    ElementoAgenda,
    EstadoDisponibilidadCuota,
)
from app.contextos.cuenta_plan.api.rutas import obtener_servicio_cuota
from app.contextos.cuenta_plan.aplicacion.cuota import ServicioCuotaDiaria
from app.contextos.cuenta_plan.dominio.cuota import CuotaDiaria
from app.contextos.cuenta_plan.dominio.medico import PlanTipo
from app.main import app

SECRETO_TEST = "secreto-super-seguro-solo-para-tests-vitalia-32b"


class _RepoConsultasMemoria:
    def __init__(self) -> None:
        self._items: dict[UUID, Consulta] = {}
        self.agenda: list[ElementoAgenda] = []

    def obtener_por_id(self, medico_id: MedicoId, consulta_id: ConsultaId) -> Consulta | None:
        item = self._items.get(consulta_id)
        if item is None or item.medico_id != medico_id:
            return None
        return item

    def obtener_activa(self, medico_id: MedicoId) -> Consulta | None:
        for item in self._items.values():
            if item.medico_id == medico_id and item.esta_activa:
                return item
        return None

    def listar_agenda(
        self,
        medico_id: MedicoId,
        inicio_dia: datetime,
        fin_dia: datetime,
    ) -> list[ElementoAgenda]:
        filtrados = [e for e in self.agenda if inicio_dia <= e.programada_para < fin_dia]
        return sorted(filtrados, key=lambda e: e.programada_para)

    def guardar(self, consulta: Consulta) -> Consulta:
        self._items[consulta.id] = consulta
        return consulta


class _LectorPacienteMemoria:
    def __init__(self) -> None:
        self.pacientes: dict[tuple[UUID, UUID], DatosPacienteConsulta] = {}

    def obtener_datos_paciente(
        self,
        medico_id: MedicoId,
        paciente_id: PacienteId,
    ) -> DatosPacienteConsulta | None:
        return self.pacientes.get((medico_id, paciente_id))


class _VerificadorCuotaMemoria:
    def __init__(self) -> None:
        self.puede_iniciar = True

    def verificar_disponibilidad(
        self,
        medico_id: MedicoId,
        ahora: datetime,
    ) -> EstadoDisponibilidadCuota:
        return EstadoDisponibilidadCuota(
            puede_iniciar=self.puede_iniciar,
            se_reinicia_en=medianoche_siguiente_ecuador(date(2026, 12, 28)),
        )


class _RepoCuotasMemoria:
    def __init__(self) -> None:
        self.cuotas: dict[tuple[UUID, date], CuotaDiaria] = {}

    def obtener_o_inicializar(self, medico_id: MedicoId, fecha: date) -> CuotaDiaria:
        clave = (medico_id, fecha)
        if clave not in self.cuotas:
            self.cuotas[clave] = CuotaDiaria(
                medico_id=medico_id,
                fecha=fecha,
                plan=PlanTipo.ESENCIAL,
                consultas_completadas=10,
                premio_otorgado=True,
            )
        return self.cuotas[clave]

    def guardar(self, cuota: CuotaDiaria) -> CuotaDiaria:
        self.cuotas[(cuota.medico_id, cuota.fecha)] = cuota
        return cuota


def _jwt_valido(medico_id: UUID) -> str:
    payload = {
        "sub": str(medico_id),
        "email": "maria.quishpe@vitalia.ec",
        "aud": "authenticated",
        "exp": datetime.now(UTC) + timedelta(minutes=30),
    }
    return jwt.encode(payload, SECRETO_TEST, algorithm="HS256")


@pytest.fixture
def entorno_atencion(
    monkeypatch: pytest.MonkeyPatch,
) -> Iterator[
    tuple[
        TestClient,
        _RepoConsultasMemoria,
        _LectorPacienteMemoria,
        _VerificadorCuotaMemoria,
    ]
]:
    obtener_configuracion.cache_clear()
    monkeypatch.setattr(
        "app.compartido.auth.obtener_configuracion",
        lambda: Configuracion(supabase_jwt_secret=SECRETO_TEST),
    )
    repo_consultas = _RepoConsultasMemoria()
    lector_pac = _LectorPacienteMemoria()
    verif_cuota = _VerificadorCuotaMemoria()
    repo_cuotas = _RepoCuotasMemoria()

    app.dependency_overrides[obtener_servicio_atencion] = lambda: ServicioAtencionClinica(
        repo_consultas=repo_consultas,
        lector_paciente=lector_pac,
        verificador_cuota=verif_cuota,
    )
    app.dependency_overrides[obtener_servicio_cuota] = lambda: ServicioCuotaDiaria(
        repo_cuotas=repo_cuotas
    )
    try:
        yield TestClient(app), repo_consultas, lector_pac, verif_cuota
    finally:
        app.dependency_overrides.clear()


def test_get_cuota_y_get_agenda_en_hora_ecuador(
    entorno_atencion: tuple[
        TestClient,
        _RepoConsultasMemoria,
        _LectorPacienteMemoria,
        _VerificadorCuotaMemoria,
    ],
) -> None:
    client, repo_consultas, _, _ = entorno_atencion
    medico_id = uuid4()
    headers = {"Authorization": f"Bearer {_jwt_valido(medico_id)}"}

    cuota = client.get("/cuota", headers=headers)
    assert cuota.status_code == 200
    assert cuota.json()["consultas_completadas"] == 10
    assert cuota.json()["premio_otorgado"] is True
    assert cuota.json()["limite_diario"] == 11
    assert cuota.json()["bloqueada"] is False

    repo_consultas.agenda = [
        ElementoAgenda(
            consulta_id=ConsultaId(uuid4()),
            paciente_id=PacienteId(uuid4()),
            paciente_nombres="Elena Cachiguango",
            paciente_numero_hc="HC-0003",
            paciente_idioma="kichwa",
            estado="programada",
            modo="interprete",
            programada_para=datetime(2026, 12, 28, 11, 0, tzinfo=ZONA_ECUADOR),
        ),
        ElementoAgenda(
            consulta_id=ConsultaId(uuid4()),
            paciente_id=PacienteId(uuid4()),
            paciente_nombres="Juan Carlos Quilumba",
            paciente_numero_hc="HC-0002",
            paciente_idioma="espanol",
            estado="programada",
            modo="mismo_idioma",
            programada_para=datetime(2026, 12, 28, 9, 0, tzinfo=ZONA_ECUADOR),
        ),
    ]

    agenda = client.get("/agenda", headers=headers, params={"fecha": "2026-12-28"})
    assert agenda.status_code == 200
    items = agenda.json()
    assert len(items) == 2
    assert items[0]["paciente_nombres"] == "Juan Carlos Quilumba"
    assert items[1]["paciente_nombres"] == "Elena Cachiguango"


def test_iniciar_consulta_valida_consentimiento_cuota_y_una_sola_activa(
    entorno_atencion: tuple[
        TestClient,
        _RepoConsultasMemoria,
        _LectorPacienteMemoria,
        _VerificadorCuotaMemoria,
    ],
) -> None:
    client, _, lector_pac, verif_cuota = entorno_atencion
    medico_id = uuid4()
    headers = {"Authorization": f"Bearer {_jwt_valido(medico_id)}"}

    pac_sin_consent = uuid4()
    pac_valido = uuid4()
    lector_pac.pacientes[(medico_id, pac_sin_consent)] = DatosPacienteConsulta(
        id=PacienteId(pac_sin_consent),
        medico_id=MedicoId(medico_id),
        nombres="Paciente Sin Consentimiento",
        idioma="espanol",
        consentimiento_audio=False,
        consentimiento_audio_en=None,
    )
    lector_pac.pacientes[(medico_id, pac_valido)] = DatosPacienteConsulta(
        id=PacienteId(pac_valido),
        medico_id=MedicoId(medico_id),
        nombres="Rosa María Farinango",
        idioma="kichwa",
        consentimiento_audio=True,
        consentimiento_audio_en=datetime.now(UTC),
    )

    resp_sin_consent = client.post(
        "/consultas/iniciar",
        headers=headers,
        json={"paciente_id": str(pac_sin_consent)},
    )
    assert resp_sin_consent.status_code == 422
    assert resp_sin_consent.json()["error"]["codigo"] == "consentimiento_audio_requerido"

    verif_cuota.puede_iniciar = False
    resp_sin_cuota = client.post(
        "/consultas/iniciar",
        headers=headers,
        json={"paciente_id": str(pac_valido)},
    )
    assert resp_sin_cuota.status_code == 422
    assert resp_sin_cuota.json()["error"]["codigo"] == "cuota_diaria_agotada"

    verif_cuota.puede_iniciar = True
    programada = client.post(
        "/consultas",
        headers=headers,
        json={
            "paciente_id": str(pac_valido),
            "programada_para": datetime(2026, 12, 28, 10, 0, tzinfo=ZONA_ECUADOR).isoformat(),
        },
    )
    assert programada.status_code == 201
    assert programada.json()["modo"] == "interprete"
    consulta_id = programada.json()["id"]

    iniciada = client.post(f"/consultas/{consulta_id}/iniciar", headers=headers)
    assert iniciada.status_code == 200
    assert iniciada.json()["estado"] == EstadoConsulta.EN_CURSO.value

    segunda = client.post(
        "/consultas/iniciar",
        headers=headers,
        json={"paciente_id": str(pac_valido)},
    )
    assert segunda.status_code == 409

    activa = client.get("/consultas/activa", headers=headers)
    assert activa.status_code == 200
    assert activa.json()["id"] == consulta_id

    dialogo = client.post(f"/consultas/{consulta_id}/dialogo", headers=headers)
    assert dialogo.status_code == 200
    assert dialogo.json()["estado"] == EstadoConsulta.EN_DIALOGO.value

    cancelada = client.post(f"/consultas/{consulta_id}/cancelar", headers=headers)
    assert cancelada.status_code == 200
    assert cancelada.json()["estado"] == EstadoConsulta.CANCELADA.value
