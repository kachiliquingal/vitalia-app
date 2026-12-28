"""Puertos del dominio de Signos Vitales (arquitectura hexagonal).

El dominio define qué necesita de un sensor, sin saber de dónde vienen los datos.
Los adaptadores viven en la capa de infraestructura y se conectan igual:

- Semana 2: el simulador IoT (`tools/iot-sim`) envía sus lecturas a core-api.
- Más adelante: equipos Bluetooth reales, con el mismo puerto.
"""

from typing import Protocol, runtime_checkable

from app.contextos.signos_vitales.dominio.lectura import Lectura


@runtime_checkable
class SensorPort(Protocol):
    """Fuente de lecturas de signos vitales (simulada o real)."""

    def leer(self) -> Lectura:
        """Toma una lectura ahora. Lanza SensorNoDisponibleError (errores.py) si no puede."""
        ...
