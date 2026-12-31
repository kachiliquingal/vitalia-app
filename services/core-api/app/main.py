"""Punto de entrada de core-api.

Aquí solo se arma la aplicación FastAPI. Las rutas de cada contexto se registran
desde su capa api a medida que se implementan (BCK-01 y siguientes).
"""

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.compartido.auth import (
    MedicoAutenticado,
    MiddlewareAuthSupabase,
    obtener_medico_actual,
)
from app.compartido.config import obtener_configuracion
from app.compartido.errores_http import registrar_manejadores_errores
from app.contextos.asistencia_kinti.api.rutas import router_dictado, router_turnos
from app.contextos.asistencia_kinti.api.rutas_puente import router_puente_ia
from app.contextos.atencion_clinica.api.rutas import router_agenda, router_consultas
from app.contextos.cuenta_plan.api.rutas import router_auth, router_cuota, router_medicos
from app.contextos.pacientes_agenda.api.rutas import router_pacientes
from app.contextos.signos_vitales.api.rutas import router_signos

config = obtener_configuracion()

app = FastAPI(
    title="VITALIA+ · core-api",
    version="0.1.0",
    description="Dominio y API de VITALIA+ (DDD y arquitectura hexagonal).",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=config.lista_cors_origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(MiddlewareAuthSupabase)
registrar_manejadores_errores(app)
app.include_router(router_auth)
app.include_router(router_medicos)
app.include_router(router_cuota)
app.include_router(router_agenda)
app.include_router(router_consultas)
app.include_router(router_pacientes)
app.include_router(router_dictado)
app.include_router(router_turnos)
app.include_router(router_signos)
app.include_router(router_puente_ia)


@app.get("/health", tags=["plataforma"])
def health() -> dict[str, str]:
    """Indica que el servicio está arriba. Lo usan Docker Compose y el hito DEV-09."""
    return {"estado": "ok", "servicio": "core-api"}


@app.get("/auth/yo", tags=["plataforma"])
def perfil_sesion(
    medico: MedicoAutenticado = Depends(obtener_medico_actual),  # noqa: B008
) -> dict[str, str | None]:
    """Devuelve la identidad del médico extraída del JWT de Supabase."""
    return {"medico_id": str(medico.id), "email": medico.email}
