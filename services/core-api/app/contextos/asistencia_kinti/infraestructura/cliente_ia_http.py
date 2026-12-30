"""Adaptador HTTP hacia services/ai con timeouts, reintentos y errores controlados."""

import logging
import time
from typing import Any

import httpx

from app.compartido.config import Configuracion
from app.compartido.errores import ErrorAplicacion
from app.contextos.asistencia_kinti.dominio.audio_temporal import ContextoAudio, FormatoAudio
from app.contextos.asistencia_kinti.dominio.puertos import (
    ResultadoTraduccion,
    ResultadoTranscripcion,
)

logger = logging.getLogger(__name__)
ESTADOS_REINTENTABLES = frozenset({502, 503, 504})


class ClienteIAHTTP:
    """Implementa TranscriptorPort y TraductorPort contra services/ai (PF-46)."""

    def __init__(
        self,
        base_url: str,
        timeout_seg: float = 15.0,
        max_reintentos: int = 2,
        espera_reintento_seg: float = 0.2,
        cliente: httpx.Client | None = None,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout_seg
        self._max_reintentos = max(0, max_reintentos)
        self._espera = espera_reintento_seg
        self._cliente = cliente

    @classmethod
    def desde_configuracion(cls, config: Configuracion) -> "ClienteIAHTTP":
        return cls(
            base_url=config.ai_service_url,
            timeout_seg=config.ai_timeout_seg,
        )

    def _enviar_post(self, ruta: str, payload: dict[str, Any]) -> dict[str, Any]:
        url = f"{self._base_url}{ruta}"
        ultimo_error: Exception | None = None

        for intento in range(self._max_reintentos + 1):
            try:
                if self._cliente is not None:
                    respuesta = self._cliente.post(url, json=payload, timeout=self._timeout)
                else:
                    respuesta = httpx.post(url, json=payload, timeout=self._timeout)
            except httpx.TimeoutException as exc:
                ultimo_error = exc
                logger.warning(
                    "Timeout llamando a services/ai (%s), intento %d.", ruta, intento + 1
                )
                if intento < self._max_reintentos:
                    time.sleep(self._espera * (intento + 1))
                    continue
                raise ErrorAplicacion(
                    mensaje="El servicio de IA tardó demasiado en responder.",
                    codigo="ia_timeout",
                    status_code=504,
                ) from exc
            except httpx.HTTPError as exc:
                ultimo_error = exc
                logger.warning("Error de red llamando a services/ai (%s).", ruta)
                if intento < self._max_reintentos:
                    time.sleep(self._espera * (intento + 1))
                    continue
                raise ErrorAplicacion(
                    mensaje="No se pudo conectar con el servicio de IA.",
                    codigo="ia_no_disponible",
                    status_code=503,
                ) from exc

            if respuesta.status_code in ESTADOS_REINTENTABLES and intento < self._max_reintentos:
                time.sleep(self._espera * (intento + 1))
                continue

            datos = _parsear_json_o_fallar(respuesta)
            if respuesta.status_code >= 400:
                _lanzar_error_desde_ia(respuesta.status_code, datos)
            return datos

        raise ErrorAplicacion(
            mensaje="El servicio de IA no respondió correctamente.",
            codigo="ia_no_disponible",
            status_code=503,
        ) from ultimo_error

    def transcribir(
        self,
        *,
        audio_ref: str,
        contexto: ContextoAudio,
        formato: FormatoAudio,
        idioma: str = "espanol",
    ) -> ResultadoTranscripcion:
        payload = {
            "audio_ref": audio_ref,
            "formato_audio": formato.value,
            "idioma": idioma,
            "contexto": contexto.value,
        }
        datos = self._enviar_post("/transcribir", payload)
        texto = datos.get("texto")
        if not isinstance(texto, str):
            raise ErrorAplicacion(
                mensaje="Respuesta inesperada del servicio de IA al transcribir.",
                codigo="ia_respuesta_invalida",
                status_code=502,
            )
        return ResultadoTranscripcion(
            texto=texto.strip(),
            idioma=str(datos.get("idioma") or idioma),
        )

    def traducir(
        self,
        *,
        texto: str,
        idioma_origen: str,
        idioma_destino: str,
        identificadores_paciente: dict[str, str | None] | None = None,
    ) -> ResultadoTraduccion:
        payload: dict[str, Any] = {
            "texto": texto,
            "idioma_origen": idioma_origen,
            "idioma_destino": idioma_destino,
            "solo_catalogo": False,
        }
        if identificadores_paciente is not None:
            payload["identificadores_paciente"] = identificadores_paciente
        datos = self._enviar_post("/traducir", payload)
        traducido = datos.get("texto_traducido")
        if not isinstance(traducido, str):
            raise ErrorAplicacion(
                mensaje="Respuesta inesperada del servicio de IA al traducir.",
                codigo="ia_respuesta_invalida",
                status_code=502,
            )
        return ResultadoTraduccion(
            texto_traducido=traducido.strip(),
            origen=str(datos.get("origen_traduccion") or "desconocido"),
        )

    def listar_frases(self, *, categoria: str | None = None) -> dict[str, Any]:
        params = {"categoria": categoria} if categoria is not None else None
        datos = self._enviar_get("/frases", params=params)
        if not isinstance(datos.get("frases"), list):
            raise ErrorAplicacion(
                mensaje="Respuesta inesperada del servicio de IA al consultar frases.",
                codigo="ia_respuesta_invalida",
                status_code=502,
            )
        return datos

    def sintetizar_voz(self, *, texto: str, idioma: str = "kichwa") -> dict[str, Any]:
        payload = {"texto": texto, "idioma": idioma}
        datos = self._enviar_post("/voz", payload)
        audio_b64 = datos.get("audio_base64")
        if not isinstance(audio_b64, str) or not audio_b64:
            raise ErrorAplicacion(
                mensaje="Respuesta inesperada del servicio de IA al sintetizar voz.",
                codigo="ia_respuesta_invalida",
                status_code=502,
            )
        return datos

    def _enviar_get(
        self,
        ruta: str,
        params: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        url = f"{self._base_url}{ruta}"
        ultimo_error: Exception | None = None

        for intento in range(self._max_reintentos + 1):
            try:
                if self._cliente is not None:
                    respuesta = self._cliente.get(url, params=params, timeout=self._timeout)
                else:
                    respuesta = httpx.get(url, params=params, timeout=self._timeout)
            except httpx.TimeoutException as exc:
                ultimo_error = exc
                logger.warning(
                    "Timeout llamando a services/ai (%s), intento %d.", ruta, intento + 1
                )
                if intento < self._max_reintentos:
                    time.sleep(self._espera * (intento + 1))
                    continue
                raise ErrorAplicacion(
                    mensaje="El servicio de IA tardó demasiado en responder.",
                    codigo="ia_timeout",
                    status_code=504,
                ) from exc
            except httpx.HTTPError as exc:
                ultimo_error = exc
                logger.warning("Error de red llamando a services/ai (%s).", ruta)
                if intento < self._max_reintentos:
                    time.sleep(self._espera * (intento + 1))
                    continue
                raise ErrorAplicacion(
                    mensaje="No se pudo conectar con el servicio de IA.",
                    codigo="ia_no_disponible",
                    status_code=503,
                ) from exc

            if respuesta.status_code in ESTADOS_REINTENTABLES and intento < self._max_reintentos:
                time.sleep(self._espera * (intento + 1))
                continue

            datos = _parsear_json_o_fallar(respuesta)
            if respuesta.status_code >= 400:
                _lanzar_error_desde_ia(respuesta.status_code, datos)
            return datos

        raise ErrorAplicacion(
            mensaje="El servicio de IA no respondió correctamente.",
            codigo="ia_no_disponible",
            status_code=503,
        ) from ultimo_error


def _parsear_json_o_fallar(respuesta: httpx.Response) -> dict[str, Any]:
    if not respuesta.content:
        return {}
    try:
        cuerpo = respuesta.json()
    except ValueError as exc:
        raise ErrorAplicacion(
            mensaje="Respuesta no válida del servicio de IA.",
            codigo="ia_respuesta_invalida",
            status_code=502,
        ) from exc
    return cuerpo if isinstance(cuerpo, dict) else {}


def _lanzar_error_desde_ia(status_code: int, datos: dict[str, Any]) -> None:
    bloque = datos.get("error")
    if isinstance(bloque, dict):
        codigo = str(bloque.get("codigo") or "error_ia")
        mensaje = str(bloque.get("mensaje") or "Error en el servicio de IA.")
        detalle = bloque.get("detalle")
    else:
        codigo = "error_ia"
        mensaje = "Error al comunicarse con el servicio de IA."
        detalle = None

    estado_http = status_code if 400 <= status_code < 600 else 502
    raise ErrorAplicacion(
        mensaje=mensaje,
        codigo=codigo,
        status_code=estado_http,
        detalle=detalle,
    )
