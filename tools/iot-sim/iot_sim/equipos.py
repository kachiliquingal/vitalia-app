"""Equipos médicos simulados: los mismos tres del Figma.

Cada equipo tiene batería y estado de conexión, como los reales. La batería
baja un poco con cada lectura y nunca queda por debajo de cero.
"""

from dataclasses import dataclass
from enum import StrEnum


class TipoEquipo(StrEnum):
    TERMOMETRO = "termometro"
    OXIMETRO = "oximetro"
    TENSIOMETRO = "tensiometro"


@dataclass
class Equipo:
    id: str
    tipo: TipoEquipo
    nombre: str
    bateria_pct: float = 100.0
    conectado: bool = True

    def gastar_bateria(self, porcentaje: float) -> None:
        """Descuenta batería sin bajar de 0 %."""
        self.bateria_pct = max(0.0, round(self.bateria_pct - porcentaje, 2))

    def a_dict(self) -> dict[str, object]:
        return {
            "id": self.id,
            "tipo": self.tipo.value,
            "nombre": self.nombre,
            "bateria_pct": round(self.bateria_pct),
            "conectado": self.conectado,
        }


def crear_equipos() -> dict[TipoEquipo, Equipo]:
    """Los tres equipos de la consulta, con batería llena y conectados."""
    return {
        TipoEquipo.TERMOMETRO: Equipo("sim-termometro-01", TipoEquipo.TERMOMETRO, "Termómetro"),
        TipoEquipo.OXIMETRO: Equipo("sim-oximetro-01", TipoEquipo.OXIMETRO, "Oxímetro"),
        TipoEquipo.TENSIOMETRO: Equipo("sim-tensiometro-01", TipoEquipo.TENSIOMETRO, "Tensiómetro"),
    }
