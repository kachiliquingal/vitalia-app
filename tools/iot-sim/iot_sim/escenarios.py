"""Escenarios de demo: qué valores generan los equipos simulados.

Cada escenario define un rango por signo vital. El simulador solo produce
lecturas; decidir si una lectura es una alerta le toca al dominio de
Signos Vitales en core-api (PF-40).
"""

from dataclasses import dataclass
from enum import StrEnum


class Escenario(StrEnum):
    NORMAL = "normal"
    FIEBRE = "fiebre"
    SPO2_BAJA = "spo2-baja"
    DESCONECTADO = "desconectado"


Rango = tuple[float, float]


@dataclass(frozen=True)
class Perfil:
    """Rangos (mínimo, máximo) de cada signo vital en un escenario."""

    temperatura_c: Rango
    spo2_pct: Rango
    sistolica_mmhg: Rango
    diastolica_mmhg: Rango
    frecuencia_cardiaca_lpm: Rango
    oximetro_conectado: bool = True


PERFILES: dict[Escenario, Perfil] = {
    # Adulto sano en reposo
    Escenario.NORMAL: Perfil(
        temperatura_c=(36.2, 37.2),
        spo2_pct=(96, 99),
        sistolica_mmhg=(110, 125),
        diastolica_mmhg=(70, 82),
        frecuencia_cardiaca_lpm=(65, 85),
    ),
    # El caso de Rosa en el Figma y en el seed: 38,4 °C con pulso algo alto
    Escenario.FIEBRE: Perfil(
        temperatura_c=(38.4, 38.4),
        spo2_pct=(95, 98),
        sistolica_mmhg=(112, 126),
        diastolica_mmhg=(72, 82),
        frecuencia_cardiaca_lpm=(90, 105),
    ),
    # Saturación por debajo de 92 % con pulso compensatorio
    Escenario.SPO2_BAJA: Perfil(
        temperatura_c=(36.4, 37.2),
        spo2_pct=(88, 91),
        sistolica_mmhg=(110, 128),
        diastolica_mmhg=(70, 84),
        frecuencia_cardiaca_lpm=(95, 110),
    ),
    # El oxímetro se desconecta: no hay SpO₂ ni pulso, el resto sigue midiendo
    Escenario.DESCONECTADO: Perfil(
        temperatura_c=(36.2, 37.2),
        spo2_pct=(96, 99),
        sistolica_mmhg=(110, 125),
        diastolica_mmhg=(70, 82),
        frecuencia_cardiaca_lpm=(65, 85),
        oximetro_conectado=False,
    ),
}
