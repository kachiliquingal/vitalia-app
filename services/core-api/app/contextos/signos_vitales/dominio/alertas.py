"""Reglas de alerta de signos vitales (servicio de dominio puro).

Umbrales y fuentes clínicas:

- Temperatura y SpO₂: NEWS2 (National Early Warning Score 2), Royal College of
  Physicians, 2017. https://www.rcp.ac.uk/resources/national-early-warning-score-news-2/
    · Temperatura 38,1–39,0 °C puntúa 1 y ≥ 39,1 °C puntúa 2 → fiebre desde 38,1 °C.
    · SpO₂ (escala 1) 92–93 % puntúa 2 y ≤ 91 % puntúa 3 → alerta desde 93 %.
      (94–95 % puntúa 1 y no se marca como alerta para no saturar al médico).
- Presión arterial: Guía ESH 2023 de hipertensión arterial (umbral de hipertensión
  ≥ 140 y/o ≥ 90 mmHg en consultorio; grado 3 ≥ 180 y/o ≥ 110 mmHg).
  https://pubmed.ncbi.nlm.nih.gov/37345492/

Las alertas apoyan el criterio del médico; no lo reemplazan.
"""

from dataclasses import dataclass
from enum import StrEnum

from app.contextos.signos_vitales.dominio.lectura import Lectura

FIEBRE_DESDE_C = 38.1
FIEBRE_GRAVE_DESDE_C = 39.1
SPO2_BAJA_HASTA_PCT = 93
SPO2_GRAVE_HASTA_PCT = 91
SISTOLICA_ALTA_DESDE_MMHG = 140
DIASTOLICA_ALTA_DESDE_MMHG = 90
SISTOLICA_GRAVE_DESDE_MMHG = 180
DIASTOLICA_GRAVE_DESDE_MMHG = 110


class TipoAlerta(StrEnum):
    """Código que se guarda en la columna `alertas` de `signos_vitales`."""

    FIEBRE = "fiebre"
    SPO2_BAJA = "spo2_baja"
    PRESION_ALTA = "presion_alta"


class Severidad(StrEnum):
    """Mismos valores que el enum `severidad_tipo` de la base de datos."""

    MODERADA = "moderada"
    GRAVE = "grave"


@dataclass(frozen=True)
class Alerta:
    tipo: TipoAlerta
    severidad: Severidad
    mensaje: str


def _alerta_fiebre(temperatura_c: float) -> Alerta | None:
    if temperatura_c < FIEBRE_DESDE_C:
        return None
    grave = temperatura_c >= FIEBRE_GRAVE_DESDE_C
    return Alerta(
        TipoAlerta.FIEBRE,
        Severidad.GRAVE if grave else Severidad.MODERADA,
        f"Fiebre: {temperatura_c:.1f} °C",
    )


def _alerta_spo2(spo2_pct: int) -> Alerta | None:
    if spo2_pct > SPO2_BAJA_HASTA_PCT:
        return None
    grave = spo2_pct <= SPO2_GRAVE_HASTA_PCT
    return Alerta(
        TipoAlerta.SPO2_BAJA,
        Severidad.GRAVE if grave else Severidad.MODERADA,
        f"Saturación de oxígeno baja: {spo2_pct} %",
    )


def _alerta_presion(sistolica: int, diastolica: int) -> Alerta | None:
    alta = sistolica >= SISTOLICA_ALTA_DESDE_MMHG or diastolica >= DIASTOLICA_ALTA_DESDE_MMHG
    if not alta:
        return None
    grave = sistolica >= SISTOLICA_GRAVE_DESDE_MMHG or diastolica >= DIASTOLICA_GRAVE_DESDE_MMHG
    return Alerta(
        TipoAlerta.PRESION_ALTA,
        Severidad.GRAVE if grave else Severidad.MODERADA,
        f"Presión arterial alta: {sistolica}/{diastolica} mmHg",
    )


def evaluar_alertas(lectura: Lectura) -> tuple[Alerta, ...]:
    """Devuelve las alertas de la lectura, en orden fijo: fiebre, SpO₂ y presión."""
    candidatas = [
        _alerta_fiebre(lectura.temperatura_c) if lectura.temperatura_c is not None else None,
        _alerta_spo2(lectura.spo2_pct) if lectura.spo2_pct is not None else None,
        _alerta_presion(lectura.presion.sistolica_mmhg, lectura.presion.diastolica_mmhg)
        if lectura.presion is not None
        else None,
    ]
    return tuple(alerta for alerta in candidatas if alerta is not None)
