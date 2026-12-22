"""Punto de entrada de core-api.

Aquí solo se arma la aplicación FastAPI. Las rutas de cada contexto se registran
desde su capa api a medida que se implementan (BCK-01 y siguientes).
"""

from fastapi import FastAPI

app = FastAPI(
    title="VITALIA+ · core-api",
    version="0.1.0",
    description="Dominio y API de VITALIA+ (DDD y arquitectura hexagonal).",
)


@app.get("/health", tags=["plataforma"])
def health() -> dict[str, str]:
    """Indica que el servicio está arriba. Lo usan Docker Compose y el hito DEV-09."""
    return {"estado": "ok", "servicio": "core-api"}
