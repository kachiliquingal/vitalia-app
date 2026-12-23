"""Configuración del simulador, leída de variables de entorno."""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Configuracion:
    core_api_url: str
    intervalo_seg: float
    escenario: str


def cargar_configuracion() -> Configuracion:
    return Configuracion(
        core_api_url=os.getenv("CORE_API_URL", "http://localhost:8000"),
        intervalo_seg=float(os.getenv("INTERVALO_SEG", "2")),
        escenario=os.getenv("ESCENARIO", "normal"),
    )
