"""Objetos de valor de una lectura de signos vitales.

Los límites de "valor posible" son los mismos CHECK de la tabla `signos_vitales`
(migración de PF-25): un valor fuera de ellos no es una alerta, es un error de
medición o de digitación, y se rechaza antes de llegar a la base de datos.
"""

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum

from app.contextos.signos_vitales.dominio.errores import LecturaInvalidaError

# (mínimo, máximo) físicamente posibles, alineados con la base de datos
LIMITES_TEMPERATURA_C = (30.0, 45.0)
LIMITES_SPO2_PCT = (0, 100)
LIMITES_SISTOLICA_MMHG = (40, 300)
LIMITES_DIASTOLICA_MMHG = (20, 200)
LIMITES_FRECUENCIA_CARDIACA_LPM = (20, 250)
PESO_MAXIMO_KG = 500.0


class Origen(StrEnum):
    """De dónde viene la lectura (enum `origen_lectura` de la base de datos)."""

    SIMULADO = "simulado"
    SENSOR = "sensor"
    MANUAL = "manual"


def _validar_rango(campo: str, valor: float, limites: tuple[float, float], unidad: str) -> None:
    minimo, maximo = limites
    if not minimo <= valor <= maximo:
        raise LecturaInvalidaError(
            f"{campo} = {valor} {unidad} está fuera de lo posible ({minimo}–{maximo} {unidad}).",
            campo=campo,
        )


@dataclass(frozen=True)
class PresionArterial:
    """Presión arterial en mmHg. La sistólica siempre es mayor que la diastólica."""

    sistolica_mmhg: int
    diastolica_mmhg: int

    def __post_init__(self) -> None:
        _validar_rango("sistolica_mmhg", self.sistolica_mmhg, LIMITES_SISTOLICA_MMHG, "mmHg")
        _validar_rango("diastolica_mmhg", self.diastolica_mmhg, LIMITES_DIASTOLICA_MMHG, "mmHg")
        if self.sistolica_mmhg <= self.diastolica_mmhg:
            raise LecturaInvalidaError(
                f"La sistólica ({self.sistolica_mmhg}) debe ser mayor que la diastólica "
                f"({self.diastolica_mmhg}).",
                campo="sistolica_mmhg",
            )

    def __str__(self) -> str:
        return f"{self.sistolica_mmhg}/{self.diastolica_mmhg} mmHg"


@dataclass(frozen=True)
class Lectura:
    """Una medición de signos vitales en un momento dado.

    Cada valor es opcional (un equipo puede estar desconectado), pero la lectura
    debe traer al menos uno. `medida_en` debe incluir zona horaria.
    """

    medida_en: datetime
    origen: Origen
    temperatura_c: float | None = None
    spo2_pct: int | None = None
    presion: PresionArterial | None = None
    frecuencia_cardiaca_lpm: int | None = None
    peso_kg: float | None = None

    def __post_init__(self) -> None:
        if self.medida_en.tzinfo is None:
            raise LecturaInvalidaError(
                "La fecha y hora de la lectura debe incluir zona horaria.", campo="medida_en"
            )
        if self.temperatura_c is not None:
            _validar_rango("temperatura_c", self.temperatura_c, LIMITES_TEMPERATURA_C, "°C")
        if self.spo2_pct is not None:
            _validar_rango("spo2_pct", self.spo2_pct, LIMITES_SPO2_PCT, "%")
        if self.frecuencia_cardiaca_lpm is not None:
            _validar_rango(
                "frecuencia_cardiaca_lpm",
                self.frecuencia_cardiaca_lpm,
                LIMITES_FRECUENCIA_CARDIACA_LPM,
                "lpm",
            )
        if self.peso_kg is not None and not 0 < self.peso_kg < PESO_MAXIMO_KG:
            raise LecturaInvalidaError(
                f"peso_kg = {self.peso_kg} kg está fuera de lo posible (0–{PESO_MAXIMO_KG} kg).",
                campo="peso_kg",
            )
        if self.esta_vacia:
            raise LecturaInvalidaError("La lectura debe traer al menos un signo vital.")

    @property
    def esta_vacia(self) -> bool:
        return all(
            valor is None
            for valor in (
                self.temperatura_c,
                self.spo2_pct,
                self.presion,
                self.frecuencia_cardiaca_lpm,
                self.peso_kg,
            )
        )
