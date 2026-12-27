"""Bus de eventos de dominio en memoria."""

from collections import defaultdict
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import UUID, uuid4


@dataclass(frozen=True)
class EventoDominio:
    """Clase base para los eventos emitidos por los contextos."""

    evento_id: UUID = field(default_factory=uuid4, kw_only=True)
    ocurrido_en: datetime = field(
        default_factory=lambda: datetime.now(UTC),
        kw_only=True,
    )


ManejadorEvento = Callable[[EventoDominio], None]


class BusEventos:
    """Despachador síncrono en memoria para comunicación entre contextos."""

    def __init__(self) -> None:
        self._suscriptores: dict[type[EventoDominio], list[ManejadorEvento]] = defaultdict(list)

    def suscribir(self, tipo_evento: type[EventoDominio], manejador: ManejadorEvento) -> None:
        """Registra un manejador para un tipo de evento concreto."""
        self._suscriptores[tipo_evento].append(manejador)

    def publicar(self, evento: EventoDominio) -> None:
        """Notifica a todos los suscriptores registrados para el evento."""
        for manejador in self._suscriptores.get(type(evento), []):
            manejador(evento)
