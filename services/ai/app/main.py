"""Punto de entrada del servicio de IA.

Los puertos (Transcriptor, Traductor, Resumidor, Sintetizador de voz) y sus
endpoints se agregan en IA-01 y siguientes. Los modelos no se descargan
durante la demo: van en un volumen de Docker (AJ-06).
"""

from fastapi import FastAPI

app = FastAPI(
    title="VITALIA+ · servicio de IA",
    version="0.1.0",
    description="Whisper, NLLB, MMS y Gemini detrás de puertos propios.",
)


@app.get("/health", tags=["plataforma"])
def health() -> dict[str, str]:
    """Indica que el servicio está arriba. Lo usan Docker Compose y el hito DEV-09."""
    return {"estado": "ok", "servicio": "ai"}
