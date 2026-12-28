"""Genera lecturas de signos vitales en JSON según el escenario elegido.

Formato definido en packages/contracts/openapi.yaml (esquema LecturaSignosVitales,
PF-41). Los nombres de los signos vitales son los de la tabla `signos_vitales`
de Supabase (PF-25):

    {
      "medida_en": "2026-12-23T19:30:00Z",
      "temperatura_c": 38.4,
      "spo2_pct": 96,
      "sistolica_mmhg": 118,
      "diastolica_mmhg": 76,
      "frecuencia_cardiaca_lpm": 92,
      "origen": "simulado",
      "escenario": "fiebre",
      "equipos": [{"id": "sim-termometro-01", "bateria_pct": 100, "conectado": true, ...}]
    }

Si un equipo está desconectado, sus valores van en null.
"""

import json
import random
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime

from iot_sim.equipos import Equipo, TipoEquipo, crear_equipos
from iot_sim.escenarios import PERFILES, Escenario, Rango

# Batería que gasta cada equipo por lectura (en %)
GASTO_BATERIA_PCT = 0.05


@dataclass(frozen=True)
class Lectura:
    medida_en: datetime
    temperatura_c: float | None
    spo2_pct: int | None
    sistolica_mmhg: int | None
    diastolica_mmhg: int | None
    frecuencia_cardiaca_lpm: int | None
    escenario: Escenario
    equipos: tuple[dict[str, object], ...]
    origen: str = "simulado"

    def a_dict(self) -> dict[str, object]:
        return {
            "medida_en": self.medida_en.isoformat().replace("+00:00", "Z"),
            "temperatura_c": self.temperatura_c,
            "spo2_pct": self.spo2_pct,
            "sistolica_mmhg": self.sistolica_mmhg,
            "diastolica_mmhg": self.diastolica_mmhg,
            "frecuencia_cardiaca_lpm": self.frecuencia_cardiaca_lpm,
            "origen": self.origen,
            "escenario": self.escenario.value,
            "equipos": list(self.equipos),
        }

    def a_json(self) -> str:
        return json.dumps(self.a_dict(), ensure_ascii=False)


def _ahora_utc() -> datetime:
    return datetime.now(UTC).replace(microsecond=0)


class GeneradorLecturas:
    """Produce una lectura nueva cada vez que se llama a `siguiente()`."""

    def __init__(
        self,
        escenario: Escenario,
        semilla: int | None = None,
        reloj: Callable[[], datetime] = _ahora_utc,
    ) -> None:
        self.escenario = escenario
        self._perfil = PERFILES[escenario]
        self._azar = random.Random(semilla)
        self._reloj = reloj
        self.equipos: dict[TipoEquipo, Equipo] = crear_equipos()
        self.equipos[TipoEquipo.OXIMETRO].conectado = self._perfil.oximetro_conectado

    def _decimal(self, rango: Rango) -> float:
        return round(self._azar.uniform(*rango), 1)

    def _entero(self, rango: Rango) -> int:
        return self._azar.randint(int(rango[0]), int(rango[1]))

    def _medir[T](self, tipo: TipoEquipo, medir: Callable[[], T]) -> T | None:
        equipo = self.equipos[tipo]
        if not equipo.conectado:
            return None
        equipo.gastar_bateria(GASTO_BATERIA_PCT)
        return medir()

    def siguiente(self) -> Lectura:
        p = self._perfil
        temperatura = self._medir(TipoEquipo.TERMOMETRO, lambda: self._decimal(p.temperatura_c))

        spo2 = pulso = None
        if self.equipos[TipoEquipo.OXIMETRO].conectado:
            spo2 = self._medir(TipoEquipo.OXIMETRO, lambda: self._entero(p.spo2_pct))
            pulso = self._entero(p.frecuencia_cardiaca_lpm)

        sistolica = diastolica = None
        if self.equipos[TipoEquipo.TENSIOMETRO].conectado:
            sistolica = self._medir(TipoEquipo.TENSIOMETRO, lambda: self._entero(p.sistolica_mmhg))
            diastolica = self._entero(p.diastolica_mmhg)

        return Lectura(
            medida_en=self._reloj(),
            temperatura_c=temperatura,
            spo2_pct=spo2,
            sistolica_mmhg=sistolica,
            diastolica_mmhg=diastolica,
            frecuencia_cardiaca_lpm=pulso,
            escenario=self.escenario,
            equipos=tuple(equipo.a_dict() for equipo in self.equipos.values()),
        )
