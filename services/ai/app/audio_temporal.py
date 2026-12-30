import logging
import re
from typing import Protocol

from redis import Redis
from redis.exceptions import RedisError, ResponseError

from app.config import ConfiguracionAI, obtener_configuracion
from app.contratos import PATRON_AUDIO_TEMPORAL_REF
from app.errores import (
    ErrorAlmacenAudioNoDisponible,
    ErrorAudioTemporalInvalido,
    ErrorAudioTemporalNoEncontrado,
    ErrorReferenciaAudioInvalida,
)

logger = logging.getLogger(__name__)

_REGEX_AUDIO_TEMPORAL_REF = re.compile(PATRON_AUDIO_TEMPORAL_REF)


class ClienteBytesRedis(Protocol):
    def get(self, name: str) -> bytes | bytearray | None: ...


class LectorAudioTemporal(Protocol):
    def leer(self, audio_ref: str) -> bytes: ...


class LectorAudioTemporalRedis:
    """Lee el Audio Temporal desde Redis solo en memoria RAM (IA-18, LOPDP)."""

    def __init__(self, cliente: ClienteBytesRedis) -> None:
        self._cliente = cliente

    def leer(self, audio_ref: str) -> bytes:
        if not isinstance(audio_ref, str) or not _REGEX_AUDIO_TEMPORAL_REF.fullmatch(audio_ref):
            raise ErrorReferenciaAudioInvalida()

        try:
            contenido = self._cliente.get(audio_ref)
        except ResponseError as exc:
            if "WRONGTYPE" in str(exc).upper():
                logger.warning("Tipo de valor invalido en Redis al leer Audio Temporal.")
                raise ErrorAudioTemporalInvalido() from exc
            logger.warning("Fallo de conexion con Redis al leer Audio Temporal.")
            raise ErrorAlmacenAudioNoDisponible() from exc
        except RedisError as exc:
            # Nunca se registran credenciales de REDIS_URL, referencias ni bytes de audio.
            logger.warning("Fallo de conexion con Redis al leer Audio Temporal.")
            raise ErrorAlmacenAudioNoDisponible() from exc

        if contenido is None:
            raise ErrorAudioTemporalNoEncontrado()

        if not isinstance(contenido, bytes | bytearray) or len(contenido) == 0:
            raise ErrorAudioTemporalInvalido()

        return bytes(contenido)

    def cerrar(self) -> None:
        cerrador = getattr(self._cliente, "close", None)
        if callable(cerrador):
            cerrador()


def crear_cliente_redis_bytes(config: ConfiguracionAI | None = None) -> Redis:
    cfg = config or obtener_configuracion()
    return Redis.from_url(
        cfg.redis_url,
        decode_responses=False,
        socket_connect_timeout=2.0,
        socket_timeout=2.0,
    )


def crear_lector_audio_temporal(
    config: ConfiguracionAI | None = None,
) -> LectorAudioTemporalRedis:
    return LectorAudioTemporalRedis(cliente=crear_cliente_redis_bytes(config))
