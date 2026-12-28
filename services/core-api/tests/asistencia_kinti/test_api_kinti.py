"""Pruebas de endpoints POST /dictado, turnos por audio/texto y borrado en Redis."""

from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import jwt
import pytest
from fastapi.testclient import TestClient

from app.compartido.config import Configuracion, obtener_configuracion
from app.compartido.errores import ErrorAplicacion
from app.compartido.ids import ConsultaId, MedicoId
from app.contextos.asistencia_kinti.api.rutas import obtener_servicio_kinti
from app.contextos.asistencia_kinti.aplicacion.servicios import ServicioAsistenciaKinti
from app.contextos.asistencia_kinti.dominio.audio_temporal import (
    ContextoAudio,
    FormatoAudio,
    ReferenciaAudioTemporal,
)
from app.contextos.asistencia_kinti.dominio.puertos import (
    ResultadoTraduccion,
    ResultadoTranscripcion,
)
from app.contextos.asistencia_kinti.dominio.turno import Turno
from app.main import app

SECRETO_TEST = "secreto-super-seguro-solo-para-tests-vitalia-32b"


class _AlmacenMemoria:
    def __init__(self) -> None:
        self.items: dict[str, bytes] = {}
        self.claves_escritas: list[str] = []

    def guardar(
        self,
        referencia: ReferenciaAudioTemporal,
        contenido: bytes,
        ttl_seg: int | None = None,
    ) -> str:
        clave = referencia.clave
        self.items[clave] = contenido
        self.claves_escritas.append(clave)
        return clave

    def eliminar(self, clave: str) -> bool:
        return self.items.pop(clave, None) is not None

    def eliminar_por_consulta(self, consulta_id: ConsultaId) -> int:
        prefijo = ReferenciaAudioTemporal.prefijo_consulta(consulta_id)
        claves = [k for k in self.items if k.startswith(prefijo)]
        for k in claves:
            del self.items[k]
        return len(claves)


class _IAFalsa:
    def __init__(self) -> None:
        self.fallar_transcripcion = False

    def transcribir(
        self,
        *,
        audio_ref: str,
        contexto: ContextoAudio,
        formato: FormatoAudio,
        idioma: str = "espanol",
    ) -> ResultadoTranscripcion:
        if self.fallar_transcripcion:
            raise ErrorAplicacion("Timeout IA", codigo="ia_timeout", status_code=504)
        return ResultadoTranscripcion(texto="¿Qué molestias tiene hoy?", idioma=idioma)

    def traducir(
        self,
        *,
        texto: str,
        idioma_origen: str,
        idioma_destino: str,
    ) -> ResultadoTraduccion:
        return ResultadoTraduccion(
            texto_traducido="¿Ima nanayta charinki kunan?",
            origen="catalogo_plan_b",
        )


class _RepoTurnosMemoria:
    def __init__(self) -> None:
        self.turnos: list[Turno] = []

    def listar_por_consulta(
        self,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
    ) -> list[Turno]:
        return sorted(
            [t for t in self.turnos if t.medico_id == medico_id and t.consulta_id == consulta_id],
            key=lambda t: t.orden,
        )

    def obtener_siguiente_orden(
        self,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
    ) -> int:
        existentes = self.listar_por_consulta(medico_id, consulta_id)
        return existentes[-1].orden + 1 if existentes else 1

    def guardar(self, turno: Turno) -> Turno:
        self.turnos.append(turno)
        return turno


class _ValidadorConsultaFalso:
    def verificar_consulta_activa(
        self,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
    ) -> str:
        return "interprete"


def _jwt_valido(medico_id: UUID) -> str:
    payload = {
        "sub": str(medico_id),
        "email": "maria.quishpe@vitalia.ec",
        "aud": "authenticated",
        "exp": datetime.now(UTC) + timedelta(minutes=30),
    }
    return jwt.encode(payload, SECRETO_TEST, algorithm="HS256")


@pytest.fixture
def entorno_kinti(
    monkeypatch: pytest.MonkeyPatch,
) -> Iterator[tuple[TestClient, _AlmacenMemoria, _IAFalsa]]:
    obtener_configuracion.cache_clear()
    monkeypatch.setattr(
        "app.compartido.auth.obtener_configuracion",
        lambda: Configuracion(supabase_jwt_secret=SECRETO_TEST),
    )
    almacen = _AlmacenMemoria()
    ia = _IAFalsa()
    repo = _RepoTurnosMemoria()

    app.dependency_overrides[obtener_servicio_kinti] = lambda: ServicioAsistenciaKinti(
        almacen_audio=almacen,
        transcriptor=ia,
        traductor=ia,
        repo_turnos=repo,
        validador_consulta=_ValidadorConsultaFalso(),
    )
    try:
        yield TestClient(app), almacen, ia
    finally:
        app.dependency_overrides.clear()


def test_dictado_transcribe_y_elimina_audio_incluso_si_ia_falla(
    entorno_kinti: tuple[TestClient, _AlmacenMemoria, _IAFalsa],
) -> None:
    client, almacen, ia = entorno_kinti
    medico_id = uuid4()
    headers = {"Authorization": f"Bearer {_jwt_valido(medico_id)}"}

    resp = client.post(
        "/dictado",
        headers=headers,
        files={"audio": ("dictado.wav", b"RIFF-bytes-dictado", "audio/wav")},
        data={"formato_audio": "wav"},
    )
    assert resp.status_code == 200
    assert resp.json()["texto"] == "¿Qué molestias tiene hoy?"
    assert almacen.items == {}
    assert almacen.claves_escritas[0].startswith(f"audio:dictado:{medico_id}:")

    ia.fallar_transcripcion = True
    resp_err = client.post(
        "/dictado",
        headers=headers,
        files={"audio": ("dictado.wav", b"RIFF-bytes-dictado", "audio/wav")},
    )
    assert resp_err.status_code == 504
    assert resp_err.json()["error"]["codigo"] == "ia_timeout"
    assert almacen.items == {}


def test_turnos_por_audio_y_texto_orden_secuencial_y_purga_redis(
    entorno_kinti: tuple[TestClient, _AlmacenMemoria, _IAFalsa],
) -> None:
    client, almacen, _ = entorno_kinti
    medico_id = uuid4()
    consulta_id = uuid4()
    headers = {"Authorization": f"Bearer {_jwt_valido(medico_id)}"}

    t1 = client.post(
        f"/consultas/{consulta_id}/turnos/audio",
        headers=headers,
        files={"audio": ("turno1.wav", b"RIFF-turno-1", "audio/wav")},
        data={
            "hablante": "medico",
            "tipo": "transcripcion",
            "idioma": "espanol",
            "traducir_a": "kichwa",
            "marca_sensor": "fiebre 38.4 °C",
        },
    )
    assert t1.status_code == 201
    assert t1.json()["orden"] == 1
    assert t1.json()["texto_traducido"] == "¿Ima nanayta charinki kunan?"
    assert t1.json()["marca_sensor"] == "fiebre 38.4 °C"
    assert almacen.items == {}

    t2 = client.post(
        f"/consultas/{consulta_id}/turnos",
        headers=headers,
        json={
            "hablante": "kinti",
            "tipo": "dialogo",
            "idioma": "espanol",
            "texto_original": "Doctora, la paciente presenta fiebre de 38.4 °C.",
        },
    )
    assert t2.status_code == 201
    assert t2.json()["orden"] == 2

    listado = client.get(f"/consultas/{consulta_id}/turnos", headers=headers)
    assert listado.status_code == 200
    assert [t["orden"] for t in listado.json()] == [1, 2]

    almacen.items[f"audio:turno:{consulta_id}:{uuid4()}"] = b"remanente"
    purga = client.delete(f"/consultas/{consulta_id}/audio-temporal", headers=headers)
    assert purga.status_code == 200
    assert purga.json()["eliminados"] == 1
    assert almacen.items == {}
