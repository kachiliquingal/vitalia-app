"""Adaptador Redis para Audio Temporal en memoria (sin persistencia, con TTL)."""

import logging

import redis
from redis.exceptions import RedisError

from app.compartido.config import Configuracion
from app.compartido.errores import ErrorAplicacion
from app.compartido.ids import ConsultaId
from app.contextos.asistencia_kinti.dominio.audio_temporal import (
    ReferenciaAudioTemporal,
    validar_contenido_audio,
)

logger = logging.getLogger(__name__)


class AlmacenAudioTemporalRedis:
    """Implementación de AlmacenAudioTemporalPort usando Redis en modo binario."""

    def __init__(
        self,
        cliente: redis.Redis,
        ttl_default_seg: int = 300,
    ) -> None:
        self._cliente = cliente
        self._ttl_default = ttl_default_seg

    @classmethod
    def desde_configuracion(cls, config: Configuracion) -> "AlmacenAudioTemporalRedis":
        """Crea el adaptador configurado en modo binario y con timeouts cortos."""
        cliente = redis.Redis.from_url(
            config.redis_url,
            decode_responses=False,
            socket_connect_timeout=2.0,
            socket_timeout=2.0,
        )
        return cls(cliente=cliente, ttl_default_seg=config.redis_audio_ttl_seg)

    def guardar(
        self,
        referencia: ReferenciaAudioTemporal,
        contenido: bytes,
        ttl_seg: int | None = None,
    ) -> str:
        datos = validar_contenido_audio(contenido)
        ttl = ttl_seg if ttl_seg is not None else self._ttl_default
        clave = referencia.clave
        try:
            self._cliente.set(clave, datos, ex=ttl)
        except RedisError as exc:
            logger.warning("Fallo al escribir audio temporal en Redis.")
            raise ErrorAplicacion(
                mensaje="El almacén temporal de audio no está disponible.",
                codigo="redis_no_disponible",
                status_code=503,
            ) from exc
        return clave

    def eliminar(self, clave: str) -> bool:
        try:
            eliminadas = int(self._cliente.delete(clave))
        except RedisError as exc:
            logger.warning("Fallo al eliminar audio temporal en Redis.")
            raise ErrorAplicacion(
                mensaje="No se pudo limpiar el audio temporal en Redis.",
                codigo="redis_no_disponible",
                status_code=503,
            ) from exc
        return eliminadas > 0

    def eliminar_por_consulta(self, consulta_id: ConsultaId) -> int:
        patron = f"{ReferenciaAudioTemporal.prefijo_consulta(consulta_id)}*"
        try:
            claves = list(self._cliente.scan_iter(match=patron))
            if not claves:
                return 0
            return int(self._cliente.delete(*claves))
        except RedisError as exc:
            logger.warning("Fallo al purgar audio temporal de la consulta en Redis.")
            raise ErrorAplicacion(
                mensaje="No se pudo purgar el audio temporal de la consulta.",
                codigo="redis_no_disponible",
                status_code=503,
            ) from exc
