"""Configuración del simulador, leída de variables de entorno.

Si existe `tools/iot-sim/.env`, sus valores se cargan antes, sin reemplazar las
variables que ya estén definidas en el entorno. Ese archivo no se sube al
repositorio (está en `.gitignore`); `.env.example` muestra qué variables existen.
"""

import os
from dataclasses import dataclass
from pathlib import Path

RUTA_ENV = Path(__file__).resolve().parent.parent / ".env"


@dataclass(frozen=True)
class Configuracion:
    core_api_url: str
    intervalo_seg: float
    escenario: str
    email: str | None = None
    password: str | None = None
    espera_reintento_seg: float = 5.0
    timeout_seg: float = 10.0


def cargar_archivo_env(ruta: Path | None = None) -> None:
    """Carga las variables de un archivo .env sin reemplazar las que ya existen."""
    archivo = ruta or RUTA_ENV
    if not archivo.is_file():
        return
    for linea in archivo.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#") or "=" not in linea:
            continue
        clave, valor = linea.split("=", 1)
        clave = clave.strip()
        valor = valor.strip().strip('"').strip("'")
        if clave and clave not in os.environ:
            os.environ[clave] = valor


def _texto_o_none(nombre: str) -> str | None:
    valor = os.getenv(nombre, "").strip()
    return valor or None


def cargar_configuracion() -> Configuracion:
    return Configuracion(
        core_api_url=os.getenv("CORE_API_URL", "http://localhost:8000"),
        intervalo_seg=float(os.getenv("INTERVALO_SEG", "2")),
        escenario=os.getenv("ESCENARIO", "normal"),
        email=_texto_o_none("CORE_API_EMAIL"),
        password=_texto_o_none("CORE_API_PASSWORD"),
        espera_reintento_seg=float(os.getenv("ESPERA_REINTENTO_SEG", "5")),
        timeout_seg=float(os.getenv("TIMEOUT_SEG", "10")),
    )
