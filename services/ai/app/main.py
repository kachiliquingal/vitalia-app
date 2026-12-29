"""Punto de entrada del servicio de IA.

Los puertos (Transcriptor, Traductor, Resumidor, Sintetizador de voz) y sus
endpoints se agregan en IA-01 y siguientes. Los modelos no se descargan
durante la demo: van en un volumen de Docker (AJ-06).
"""

from fastapi import FastAPI

from app.contratos import RespuestaSalud
from app.errores import registrar_manejadores_errores

app = FastAPI(
    title="VITALIA+ · servicio de IA",
    version="0.1.0",
    description="Whisper, NLLB, MMS y Gemini detrás de puertos propios.",
)
registrar_manejadores_errores(app)


@app.get("/health", response_model=RespuestaSalud, tags=["plataforma"])
def health() -> RespuestaSalud:
    """Indica que el servicio está arriba. Lo usan Docker Compose y el hito DEV-09."""
    return RespuestaSalud()
