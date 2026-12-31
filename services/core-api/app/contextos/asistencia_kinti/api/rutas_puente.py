"""Endpoints puente hacia services/ai: GET /frases (Plan B) y POST /voz (TTS Kichwa)."""

from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, ConfigDict, Field

from app.compartido.auth import MedicoAutenticado, obtener_medico_actual
from app.compartido.config import obtener_configuracion
from app.contextos.asistencia_kinti.dominio.puertos_ia import (
    CatalogoFrasesPort,
    SintetizadorVozPort,
)
from app.contextos.asistencia_kinti.infraestructura.cliente_ia_http import ClienteIAHTTP

CategoriaFrase = Literal[
    "saludo",
    "anamnesis",
    "examen_fisico",
    "indicaciones",
    "entrega_hablada",
]

router_puente_ia = APIRouter(tags=["asistencia-kinti"])


class FraseClinicaResponse(BaseModel):
    id: str
    categoria: CategoriaFrase
    texto_espanol: str
    texto_kichwa: str


class CatalogoFrasesResponse(BaseModel):
    total: int
    frases: list[FraseClinicaResponse]


class SolicitudVozRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    texto: str = Field(..., min_length=1, max_length=1000)
    idioma: Literal["kichwa"] = "kichwa"


class RespuestaVozResponse(BaseModel):
    audio_base64: str
    formato_audio: Literal["wav"] = "wav"
    frecuencia_hz: Literal[16000] = 16000
    duracion_ms: int
    idioma: Literal["kichwa"] = "kichwa"
    texto_normalizado: str
    modelo: str


def obtener_cliente_puente_ia() -> ClienteIAHTTP:
    """Construye el adaptador HTTP hacia services/ai para /frases y /voz."""
    return ClienteIAHTTP.desde_configuracion(obtener_configuracion())


@router_puente_ia.get("/frases", response_model=CatalogoFrasesResponse)
def listar_frases_plan_b(
    _medico_auth: Annotated[MedicoAutenticado, Depends(obtener_medico_actual)],
    cliente: Annotated[CatalogoFrasesPort, Depends(obtener_cliente_puente_ia)],
    categoria: Annotated[CategoriaFrase | None, Query()] = None,
) -> CatalogoFrasesResponse:
    """Devuelve el catálogo clínico Plan B en Kichwa vía services/ai."""
    datos = cliente.listar_frases(categoria=categoria)
    return CatalogoFrasesResponse.model_validate(datos)


@router_puente_ia.post("/voz", response_model=RespuestaVozResponse)
def sintetizar_voz_kichwa(
    cuerpo: SolicitudVozRequest,
    _medico_auth: Annotated[MedicoAutenticado, Depends(obtener_medico_actual)],
    cliente: Annotated[SintetizadorVozPort, Depends(obtener_cliente_puente_ia)],
) -> RespuestaVozResponse:
    """Sintetiza texto en Kichwa a WAV (base64) vía services/ai sin persistir audio."""
    datos = cliente.sintetizar_voz(texto=cuerpo.texto, idioma=cuerpo.idioma)
    return RespuestaVozResponse.model_validate(datos)
