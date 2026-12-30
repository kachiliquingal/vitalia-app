"""Pruebas de endpoints del cierre clínico: borrador, 2 pasos, alergias, entrega y rollback."""

from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import UUID, uuid4

import jwt
import pytest
from fastapi.testclient import TestClient

from app.compartido.config import Configuracion, obtener_configuracion
from app.compartido.errores import ErrorAplicacion
from app.compartido.ids import ConsultaId, MedicoId, PacienteId
from app.contextos.atencion_clinica.api.rutas_cierre import obtener_servicio_cierre
from app.contextos.atencion_clinica.aplicacion.servicio_cierre import ServicioCierreClinico
from app.contextos.atencion_clinica.dominio.consulta import Consulta, EstadoConsulta, ModoConsulta
from app.contextos.atencion_clinica.dominio.puertos_cierre import ResultadoGuardadoAtomico
from app.contextos.atencion_clinica.dominio.receta import LineaReceta
from app.contextos.atencion_clinica.dominio.resumen_clinico import ResumenClinico
from app.main import app

SECRETO_TEST = "secreto-super-seguro-solo-para-tests-vitalia-32b"


class _RepoConsultasMemoria:
    def __init__(self) -> None:
        self.items: dict[UUID, Consulta] = {}

    def agregar(self, consulta: Consulta) -> None:
        self.items[consulta.id] = consulta

    def obtener_por_id(self, medico_id: MedicoId, consulta_id: ConsultaId) -> Consulta | None:
        c = self.items.get(consulta_id)
        return c if c is not None and c.medico_id == medico_id else None

    def obtener_activa(self, medico_id: MedicoId) -> Consulta | None:
        return None

    def listar_agenda(self, medico_id: MedicoId, desde: datetime, hasta: datetime) -> list:
        return []

    def guardar(self, consulta: Consulta) -> Consulta:
        self.items[consulta.id] = consulta
        return consulta


class _RepoResumenesMemoria:
    def __init__(self) -> None:
        self.items: dict[UUID, ResumenClinico] = {}

    def obtener_por_consulta(
        self,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
    ) -> ResumenClinico | None:
        r = self.items.get(consulta_id)
        return r if r is not None and r.medico_id == medico_id else None

    def guardar(self, resumen: ResumenClinico) -> ResumenClinico:
        self.items[resumen.consulta_id] = resumen
        return resumen


class _RepoRecetaMemoria:
    def __init__(self) -> None:
        self.items: dict[UUID, LineaReceta] = {}

    def listar_por_consulta(
        self,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
    ) -> list[LineaReceta]:
        return [
            item
            for item in self.items.values()
            if item.medico_id == medico_id and item.consulta_id == consulta_id
        ]

    def obtener_por_id(
        self,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
        item_id: UUID,
    ) -> LineaReceta | None:
        item = self.items.get(item_id)
        if item and item.medico_id == medico_id and item.consulta_id == consulta_id:
            return item
        return None

    def guardar(self, linea: LineaReceta) -> LineaReceta:
        self.items[linea.id] = linea
        return linea

    def eliminar(self, medico_id: MedicoId, consulta_id: ConsultaId, item_id: UUID) -> bool:
        item = self.obtener_por_id(medico_id, consulta_id, item_id)
        if item is None:
            return False
        del self.items[item_id]
        return True


class _LectorAlergiasMemoria:
    def __init__(self) -> None:
        self.por_paciente: dict[UUID, list[str]] = {}

    def listar_alergias_activas(self, medico_id: MedicoId, paciente_id: PacienteId) -> list[str]:
        return list(self.por_paciente.get(paciente_id, []))


class _IACierreFalsa:
    def generar_borrador(self, payload: dict[str, Any]) -> dict[str, Any]:
        return {
            "es_borrador": True,
            "texto_anonimizado": True,
            "motivo_sintomas": "Dolor de garganta y fiebre de 38.4 °C",
            "diagnostico_sugerido": "Faringitis aguda",
            "indicaciones": "Líquidos tibios y reposo",
            "idioma_entrega": payload.get("idioma_entrega", "espanol"),
        }

    def traducir_entrega(self, *, texto: str, idioma_origen: str, idioma_destino: str) -> str:
        return f"[{idioma_destino}] {texto}"


class _PurgadorMemoria:
    def __init__(self) -> None:
        self.llamadas: list[UUID] = []

    def purgar_audio_consulta(self, consulta_id: ConsultaId) -> int:
        self.llamadas.append(consulta_id)
        return 2


class _UnidadGuardadoMemoria:
    def __init__(self) -> None:
        self.fallar = False
        self.guardadas: list[UUID] = []

    def guardar_en_transaccion(
        self,
        *,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
        resumen: ResumenClinico,
        cuando: datetime,
    ) -> ResultadoGuardadoAtomico:
        if self.fallar:
            raise ErrorAplicacion("Fallo en cuota", codigo="error_bd", status_code=500)
        self.guardadas.append(consulta_id)
        return ResultadoGuardadoAtomico(
            consulta_id=consulta_id,
            guardada_en=cuando,
            signos_validados=3,
            consultas_completadas_hoy=10,
            premio_otorgado=True,
            audio_purgado=0,
        )


def _jwt_valido(medico_id: UUID) -> str:
    payload = {
        "sub": str(medico_id),
        "email": "maria.quishpe@vitalia.ec",
        "aud": "authenticated",
        "exp": datetime.now(UTC) + timedelta(minutes=30),
    }
    return jwt.encode(payload, SECRETO_TEST, algorithm="HS256")


@pytest.fixture
def entorno_cierre(
    monkeypatch: pytest.MonkeyPatch,
) -> Iterator[
    tuple[
        TestClient,
        _RepoConsultasMemoria,
        _LectorAlergiasMemoria,
        _PurgadorMemoria,
        _UnidadGuardadoMemoria,
    ]
]:
    obtener_configuracion.cache_clear()
    monkeypatch.setattr(
        "app.compartido.auth.obtener_configuracion",
        lambda: Configuracion(supabase_jwt_secret=SECRETO_TEST),
    )
    repo_consultas = _RepoConsultasMemoria()
    repo_resumenes = _RepoResumenesMemoria()
    repo_receta = _RepoRecetaMemoria()
    lector_alergias = _LectorAlergiasMemoria()
    purgador = _PurgadorMemoria()
    unidad = _UnidadGuardadoMemoria()

    app.dependency_overrides[obtener_servicio_cierre] = lambda: ServicioCierreClinico(
        repo_consultas=repo_consultas,
        repo_resumenes=repo_resumenes,
        repo_receta=repo_receta,
        lector_alergias=lector_alergias,
        cliente_ia=_IACierreFalsa(),
        purgador_audio=purgador,
        unidad_guardado=unidad,
    )
    try:
        yield TestClient(app), repo_consultas, lector_alergias, purgador, unidad
    finally:
        app.dependency_overrides.clear()


def _consulta_en_dialogo(medico_id: UUID, paciente_id: UUID) -> Consulta:
    return Consulta.reconstruir(
        id=ConsultaId(uuid4()),
        medico_id=MedicoId(medico_id),
        paciente_id=PacienteId(paciente_id),
        estado=EstadoConsulta.EN_DIALOGO,
        modo=ModoConsulta.INTERPRETE,
        programada_para=None,
        iniciada_en=datetime.now(UTC) - timedelta(minutes=10),
        guardada_en=None,
        nota_clinica=None,
        creado_en=datetime.now(UTC) - timedelta(minutes=10),
    )


def test_flujo_completo_borrador_receta_alergias_validacion_entrega_y_guardado(
    entorno_cierre: tuple[
        TestClient,
        _RepoConsultasMemoria,
        _LectorAlergiasMemoria,
        _PurgadorMemoria,
        _UnidadGuardadoMemoria,
    ],
) -> None:
    client, repo_consultas, lector_alergias, purgador, unidad = entorno_cierre
    medico_id = uuid4()
    paciente_id = uuid4()
    consulta = _consulta_en_dialogo(medico_id, paciente_id)
    repo_consultas.agregar(consulta)
    lector_alergias.por_paciente[paciente_id] = ["Penicilina"]
    headers = {"Authorization": f"Bearer {_jwt_valido(medico_id)}"}

    # 1. Generar borrador IA y purgar audio en Redis
    resp_borrador = client.post(
        f"/consultas/{consulta.id}/resumen/borrador",
        headers=headers,
        json={
            "turnos": [
                {"orden": 1, "hablante": "paciente", "idioma": "kichwa", "texto": "Kunka nanawan"}
            ],
            "idioma_entrega": "kichwa",
        },
    )
    assert resp_borrador.status_code == 201
    assert resp_borrador.json()["borrador"]["es_borrador"] is True
    assert len(purgador.llamadas) == 1

    # 2. Editar resumen con diagnóstico CIE-10 y origen voz (borrador sigue intacto)
    resp_edit = client.put(
        f"/consultas/{consulta.id}/resumen",
        headers=headers,
        json={
            "motivo_sintomas": "Odinofagia y fiebre 38.4 °C",
            "diagnostico": "Faringitis aguda",
            "diagnostico_cie10": "j02.9",
            "diagnostico_origen": "voz",
            "indicaciones": "Líquidos tibios y reposo 48 horas",
            "idioma_entrega": "kichwa",
        },
    )
    assert resp_edit.status_code == 200
    assert resp_edit.json()["diagnostico_cie10"] == "J02.9"
    assert resp_edit.json()["borrador"]["diagnostico_sugerido"] == "Faringitis aguda"

    # 3. Agregar medicamento con cruce de alergia (Amoxicilina vs Penicilina)
    resp_item = client.post(
        f"/consultas/{consulta.id}/receta",
        headers=headers,
        json={
            "medicamento": "Amoxicilina",
            "concentracion": "500 mg",
            "via": "Oral",
            "frecuencia": "Cada 8 horas",
            "duracion": "7 días",
        },
    )
    assert resp_item.status_code == 201
    item_id = resp_item.json()["id"]
    assert resp_item.json()["alerta_alergia"] is True
    assert resp_item.json()["alerta_aceptada_por_medico"] is False

    # 4. Paso 1 OK, pero Paso 2 se bloquea mientras la alerta no sea aceptada
    p1 = client.post(f"/consultas/{consulta.id}/resumen/confirmar", headers=headers)
    assert p1.status_code == 200
    assert p1.json()["resumen_confirmado_en"] is not None

    p2_bloqueado = client.post(
        f"/consultas/{consulta.id}/resumen/confirmar-alergias",
        headers=headers,
    )
    assert p2_bloqueado.status_code == 422
    assert p2_bloqueado.json()["error"]["codigo"] == "alerta_alergia_pendiente"

    # 5. Aceptar alerta y completar Paso 2
    aceptar = client.post(
        f"/consultas/{consulta.id}/receta/{item_id}/aceptar-alerta",
        headers=headers,
    )
    assert aceptar.status_code == 200
    assert aceptar.json()["alerta_aceptada_por_medico"] is True

    p2 = client.post(f"/consultas/{consulta.id}/resumen/confirmar-alergias", headers=headers)
    assert p2.status_code == 200
    assert p2.json()["validacion_medica_completa"] is True

    # 6. Preparar entrega hablada en Kichwa (solo texto traducido)
    entrega = client.post(
        f"/consultas/{consulta.id}/entrega",
        headers=headers,
        json={"idioma_entrega": "kichwa"},
    )
    assert entrega.status_code == 200
    assert entrega.json()["entrega_texto"].startswith("[kichwa] Indicaciones:")

    # 7. Guardado atómico con premio +1, signos validados y purga final de audio
    guardar = client.post(f"/consultas/{consulta.id}/guardar", headers=headers)
    assert guardar.status_code == 200
    cuerpo = guardar.json()
    assert cuerpo["estado"] == "guardada"
    assert cuerpo["signos_validados"] == 3
    assert cuerpo["consultas_completadas_hoy"] == 10
    assert cuerpo["premio_otorgado"] is True
    assert cuerpo["audio_purgado"] == 2
    assert len(purgador.llamadas) == 2
    assert unidad.guardadas == [consulta.id]


def test_bloquea_guardado_incompleto_propaga_rollback_y_aisla_entre_medicos(
    entorno_cierre: tuple[
        TestClient,
        _RepoConsultasMemoria,
        _LectorAlergiasMemoria,
        _PurgadorMemoria,
        _UnidadGuardadoMemoria,
    ],
) -> None:
    client, repo_consultas, _, purgador, unidad = entorno_cierre
    medico_a = uuid4()
    medico_b = uuid4()
    consulta = _consulta_en_dialogo(medico_a, uuid4())
    repo_consultas.agregar(consulta)

    headers_a = {"Authorization": f"Bearer {_jwt_valido(medico_a)}"}
    headers_b = {"Authorization": f"Bearer {_jwt_valido(medico_b)}"}

    # Otro médico recibe 404
    assert client.get(f"/consultas/{consulta.id}/resumen", headers=headers_b).status_code == 404

    # Sin confirmar paso 1 ni paso 2 no se guarda
    client.put(
        f"/consultas/{consulta.id}/resumen",
        headers=headers_a,
        json={"motivo_sintomas": "Cefalea"},
    )
    err_p1 = client.post(f"/consultas/{consulta.id}/guardar", headers=headers_a)
    assert err_p1.status_code == 422
    assert err_p1.json()["error"]["codigo"] == "resumen_no_confirmado"

    # Confirmando ambos pasos, si falla la transacción no se marca guardada ni purga audio
    client.post(f"/consultas/{consulta.id}/resumen/confirmar", headers=headers_a)
    client.post(f"/consultas/{consulta.id}/resumen/confirmar-alergias", headers=headers_a)

    unidad.fallar = True
    err_tx = client.post(f"/consultas/{consulta.id}/guardar", headers=headers_a)
    assert err_tx.status_code == 500
    assert unidad.guardadas == []
    assert purgador.llamadas == []

    # Eliminar línea de receta devuelve 204
    creada = client.post(
        f"/consultas/{consulta.id}/receta",
        headers=headers_a,
        json={"medicamento": "Paracetamol", "frecuencia": "Cada 8 h", "duracion": "3 días"},
    )
    item_id = creada.json()["id"]
    borrada = client.delete(f"/consultas/{consulta.id}/receta/{item_id}", headers=headers_a)
    assert borrada.status_code == 204


def test_no_permite_editar_consulta_guardada_ni_cancelada_pero_si_consultar(
    entorno_cierre: tuple[
        TestClient,
        _RepoConsultasMemoria,
        _LectorAlergiasMemoria,
        _PurgadorMemoria,
        _UnidadGuardadoMemoria,
    ],
) -> None:
    client, repo_consultas, lector_alergias, _, _ = entorno_cierre
    medico_id = uuid4()
    paciente_id = uuid4()
    consulta = _consulta_en_dialogo(medico_id, paciente_id)
    repo_consultas.agregar(consulta)
    lector_alergias.por_paciente[paciente_id] = ["Penicilina"]
    headers = {"Authorization": f"Bearer {_jwt_valido(medico_id)}"}

    # Crear resumen y receta mientras la consulta está editable
    client.put(
        f"/consultas/{consulta.id}/resumen",
        headers=headers,
        json={
            "motivo_sintomas": "Fiebre",
            "diagnostico": "Faringitis",
            "diagnostico_origen": "manual",
            "indicaciones": "Reposo",
        },
    )
    resp_item = client.post(
        f"/consultas/{consulta.id}/receta",
        headers=headers,
        json={
            "medicamento": "Amoxicilina",
            "frecuencia": "Cada 8 horas",
            "duracion": "7 días",
        },
    )
    item_id = resp_item.json()["id"]

    # Pasar la consulta a GUARDADA
    repo_consultas.agregar(
        Consulta.reconstruir(
            id=consulta.id,
            medico_id=MedicoId(medico_id),
            paciente_id=PacienteId(paciente_id),
            estado=EstadoConsulta.GUARDADA,
            modo=ModoConsulta.INTERPRETE,
            programada_para=None,
            iniciada_en=datetime.now(UTC) - timedelta(minutes=10),
            guardada_en=datetime.now(UTC),
            nota_clinica=None,
            creado_en=datetime.now(UTC) - timedelta(minutes=10),
        )
    )

    # Los GET siguen permitidos en consulta guardada
    assert client.get(f"/consultas/{consulta.id}/resumen", headers=headers).status_code == 200
    assert client.get(f"/consultas/{consulta.id}/receta", headers=headers).status_code == 200

    # Todas las modificaciones deben devolver 409 consulta_no_activa
    peticiones_bloqueadas = [
        client.post(
            f"/consultas/{consulta.id}/resumen/borrador",
            headers=headers,
            json={
                "turnos": [{"orden": 1, "hablante": "medico", "idioma": "espanol", "texto": "Hola"}]
            },
        ),
        client.put(
            f"/consultas/{consulta.id}/resumen",
            headers=headers,
            json={"motivo_sintomas": "CAMBIADO"},
        ),
        client.post(f"/consultas/{consulta.id}/resumen/confirmar", headers=headers),
        client.post(f"/consultas/{consulta.id}/resumen/confirmar-alergias", headers=headers),
        client.post(
            f"/consultas/{consulta.id}/receta",
            headers=headers,
            json={"medicamento": "Paracetamol", "frecuencia": "Cada 8 h", "duracion": "3 días"},
        ),
        client.post(
            f"/consultas/{consulta.id}/receta/{item_id}/aceptar-alerta",
            headers=headers,
        ),
        client.delete(f"/consultas/{consulta.id}/receta/{item_id}", headers=headers),
        client.post(
            f"/consultas/{consulta.id}/entrega",
            headers=headers,
            json={"idioma_entrega": "espanol"},
        ),
    ]
    for resp in peticiones_bloqueadas:
        assert resp.status_code == 409
        assert resp.json()["error"]["codigo"] == "consulta_no_activa"

    # También bloquea edición sobre consulta CANCELADA
    consulta_cancelada = Consulta.reconstruir(
        id=ConsultaId(uuid4()),
        medico_id=MedicoId(medico_id),
        paciente_id=PacienteId(paciente_id),
        estado=EstadoConsulta.CANCELADA,
        modo=ModoConsulta.MISMO_IDIOMA,
        programada_para=None,
        iniciada_en=None,
        guardada_en=None,
        nota_clinica=None,
        creado_en=datetime.now(UTC) - timedelta(minutes=5),
    )
    repo_consultas.agregar(consulta_cancelada)

    resp_cancelada = client.put(
        f"/consultas/{consulta_cancelada.id}/resumen",
        headers=headers,
        json={"motivo_sintomas": "Intento en cancelada"},
    )
    assert resp_cancelada.status_code == 409
    assert resp_cancelada.json()["error"]["codigo"] == "consulta_no_activa"
