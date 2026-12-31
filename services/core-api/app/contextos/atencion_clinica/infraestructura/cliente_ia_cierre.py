"""Adaptadores HTTP hacia services/ai (/resumen, /traducir) y purga de Redis."""

import logging
from typing import Any

import httpx
import redis
from redis.exceptions import RedisError

from app.compartido.config import Configuracion
from app.compartido.errores import ErrorAplicacion
from app.compartido.ids import ConsultaId

logger = logging.getLogger(__name__)


class ClienteIACierreHTTP:
    """Implementa ClienteIACierrePort contra services/ai (ai-openapi.yaml)."""

    def __init__(
        self,
        base_url: str,
        timeout_seg: float = 15.0,
        cliente: httpx.Client | None = None,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._timeout = timeout_seg
        self._cliente = cliente

    @classmethod
    def desde_configuracion(cls, config: Configuracion) -> "ClienteIACierreHTTP":
        return cls(base_url=config.ai_service_url, timeout_seg=config.ai_timeout_seg)

    def _post(self, ruta: str, payload: dict[str, Any]) -> dict[str, Any]:
        url = f"{self._base_url}{ruta}"
        try:
            if self._cliente is not None:
                resp = self._cliente.post(url, json=payload, timeout=self._timeout)
            else:
                resp = httpx.post(url, json=payload, timeout=self._timeout)
        except httpx.TimeoutException as exc:
            logger.warning("Timeout llamando a services/ai (%s).", ruta)
            raise ErrorAplicacion(
                mensaje="El servicio de IA tardó demasiado en responder.",
                codigo="ia_timeout",
                status_code=504,
            ) from exc
        except httpx.HTTPError as exc:
            logger.warning("Error de red llamando a services/ai (%s).", ruta)
            raise ErrorAplicacion(
                mensaje="No se pudo conectar con el servicio de IA.",
                codigo="ia_no_disponible",
                status_code=503,
            ) from exc

        try:
            datos = resp.json() if resp.content else {}
        except ValueError as exc:
            raise ErrorAplicacion(
                mensaje="Respuesta inválida del servicio de IA.",
                codigo="ia_respuesta_invalida",
                status_code=502,
            ) from exc

        if resp.status_code >= 400:
            bloque = datos.get("error") if isinstance(datos, dict) else None
            codigo = (
                str(bloque.get("codigo") or "error_ia")
                if isinstance(bloque, dict)
                else "error_ia"
            )
            mensaje = (
                str(bloque.get("mensaje") or "Error en el servicio de IA.")
                if isinstance(bloque, dict)
                else "Error en el servicio de IA."
            )
            estado = resp.status_code if 400 <= resp.status_code < 600 else 502
            raise ErrorAplicacion(mensaje=mensaje, codigo=codigo, status_code=estado)

        if not isinstance(datos, dict):
            raise ErrorAplicacion(
                mensaje="Respuesta inesperada del servicio de IA.",
                codigo="ia_respuesta_invalida",
                status_code=502,
            )
        return datos

    def generar_borrador(self, payload: dict[str, Any]) -> dict[str, Any]:
        return self._post("/resumen", payload)

    def traducir_entrega(
        self,
        *,
        texto: str,
        idioma_origen: str,
        idioma_destino: str,
        identificadores_paciente: dict[str, str | None] | None = None,
    ) -> str:
        payload: dict[str, Any] = {
            "texto": texto,
            "idioma_origen": idioma_origen,
            "idioma_destino": idioma_destino,
            "solo_catalogo": False,
        }
        if identificadores_paciente is not None:
            payload["identificadores_paciente"] = identificadores_paciente
        datos = self._post("/traducir", payload)
        traducido = datos.get("texto_traducido")
        if not isinstance(traducido, str) or not traducido.strip():
            raise ErrorAplicacion(
                mensaje="El servicio de IA no devolvió una traducción válida.",
                codigo="ia_respuesta_invalida",
                status_code=502,
            )
        return traducido.strip()


class PurgadorAudioRedis:
    """Purga claves audio:turno:{consulta_id}:* en Redis sin persistencia."""

    def __init__(self, cliente: redis.Redis) -> None:
        self._cliente = cliente

    @classmethod
    def desde_configuracion(cls, config: Configuracion) -> "PurgadorAudioRedis":
        cliente = redis.Redis.from_url(
            config.redis_url,
            decode_responses=False,
            socket_connect_timeout=2.0,
            socket_timeout=2.0,
        )
        return cls(cliente=cliente)

    def purgar_audio_consulta(self, consulta_id: ConsultaId) -> int:
        patron = f"audio:turno:{consulta_id}:*"
        try:
            claves = list(self._cliente.scan_iter(match=patron))
            if not claves:
                return 0
            return int(self._cliente.delete(*claves))
        except RedisError:
            logger.warning("No se pudo purgar el audio temporal en Redis al cerrar consulta.")
            return 0
