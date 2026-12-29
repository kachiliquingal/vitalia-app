"""Endpoints FastAPI de Signos Vitales alineados con openapi.yaml (PF-93)."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.compartido.auth import MedicoAutenticado, obtener_medico_actual
from app.compartido.bd import obtener_sesion
from app.compartido.ids import ConsultaId, MedicoId
from app.contextos.signos_vitales.api.esquemas import (
    LecturaSignosRegistradaResponse,
    LecturaSignosVitalesRequest,
    ResultadoValidacionSignosResponse,
)
from app.contextos.signos_vitales.aplicacion.servicios import (
    DatosLecturaSignos,
    ServicioSignosVitales,
)
from app.contextos.signos_vitales.infraestructura.repositorio_signos import (
    RepositorioSignosSQLAlchemy,
    ValidadorConsultaSignosSQLAlchemy,
)

router_signos = APIRouter(prefix="/consultas", tags=["signos-vitales"])


def obtener_servicio_signos(
    sesion: Annotated[Session, Depends(obtener_sesion)],
) -> ServicioSignosVitales:
    """Construye ServicioSignosVitales con los adaptadores SQLAlchemy."""
    return ServicioSignosVitales(
        repo_signos=RepositorioSignosSQLAlchemy(sesion),
        validador_consulta=ValidadorConsultaSignosSQLAlchemy(sesion),
    )


@router_signos.post(
    "/{consulta_id}/signos",
    response_model=LecturaSignosRegistradaResponse,
    status_code=status.HTTP_201_CREATED,
)
def registrar_signos(
    consulta_id: UUID,
    cuerpo: LecturaSignosVitalesRequest,
    medico_auth: Annotated[MedicoAutenticado, Depends(obtener_medico_actual)],
    servicio: Annotated[ServicioSignosVitales, Depends(obtener_servicio_signos)],
) -> LecturaSignosRegistradaResponse:
    """Registra una lectura de signos vitales en la consulta activa."""
    datos = DatosLecturaSignos(
        medida_en=cuerpo.medida_en,
        origen=cuerpo.origen,
        temperatura_c=float(cuerpo.temperatura_c) if cuerpo.temperatura_c is not None else None,
        spo2_pct=cuerpo.spo2_pct,
        sistolica_mmhg=cuerpo.sistolica_mmhg,
        diastolica_mmhg=cuerpo.diastolica_mmhg,
        frecuencia_cardiaca_lpm=cuerpo.frecuencia_cardiaca_lpm,
        peso_kg=float(cuerpo.peso_kg) if cuerpo.peso_kg is not None else None,
    )
    registro = servicio.registrar_lectura(
        medico_id=MedicoId(medico_auth.id),
        consulta_id=ConsultaId(consulta_id),
        datos=datos,
    )
    return LecturaSignosRegistradaResponse.desde_dominio(registro)


@router_signos.get(
    "/{consulta_id}/signos",
    response_model=list[LecturaSignosRegistradaResponse],
)
def listar_signos(
    consulta_id: UUID,
    medico_auth: Annotated[MedicoAutenticado, Depends(obtener_medico_actual)],
    servicio: Annotated[ServicioSignosVitales, Depends(obtener_servicio_signos)],
    solo_pendientes: Annotated[bool, Query()] = False,
) -> list[LecturaSignosRegistradaResponse]:
    """Lista las lecturas de la consulta ordenadas por medida_en ascendente."""
    registros = servicio.listar_lecturas(
        medico_id=MedicoId(medico_auth.id),
        consulta_id=ConsultaId(consulta_id),
        solo_pendientes=solo_pendientes,
    )
    return [LecturaSignosRegistradaResponse.desde_dominio(r) for r in registros]


@router_signos.post(
    "/{consulta_id}/signos/validar",
    response_model=ResultadoValidacionSignosResponse,
)
def validar_signos(
    consulta_id: UUID,
    medico_auth: Annotated[MedicoAutenticado, Depends(obtener_medico_actual)],
    servicio: Annotated[ServicioSignosVitales, Depends(obtener_servicio_signos)],
) -> ResultadoValidacionSignosResponse:
    """Valida todas las lecturas pendientes de la consulta de forma idempotente."""
    resultado = servicio.validar_lecturas_pendientes(
        medico_id=MedicoId(medico_auth.id),
        consulta_id=ConsultaId(consulta_id),
    )
    return ResultadoValidacionSignosResponse(
        validadas=resultado.validadas,
        lecturas=[LecturaSignosRegistradaResponse.desde_dominio(r) for r in resultado.lecturas],
    )
