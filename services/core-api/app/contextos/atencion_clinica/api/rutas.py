"""Endpoints FastAPI de Agenda diaria (/agenda) y ciclo de vida (/consultas)."""

from datetime import date
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.compartido.auth import MedicoAutenticado, obtener_medico_actual
from app.compartido.bd import obtener_sesion
from app.compartido.ids import ConsultaId, MedicoId, PacienteId
from app.contextos.atencion_clinica.api.esquemas import (
    ConsultaResponse,
    ElementoAgendaResponse,
    IniciarConsultaDirectaRequest,
    IniciarConsultaProgramadaRequest,
    ProgramarConsultaRequest,
)
from app.contextos.atencion_clinica.api.rutas_cierre import router_cierre
from app.contextos.atencion_clinica.aplicacion.servicios import (
    DatosProgramarConsulta,
    ServicioAtencionClinica,
)
from app.contextos.atencion_clinica.infraestructura.adaptadores_externos import (
    LectorPacienteConsultaSQLAlchemy,
    VerificadorCuotaSQLAlchemy,
)
from app.contextos.atencion_clinica.infraestructura.repositorio_consultas import (
    RepositorioConsultasSQLAlchemy,
)

router_agenda = APIRouter(prefix="/agenda", tags=["atencion-clinica"])
router_consultas = APIRouter(prefix="/consultas", tags=["atencion-clinica"])


def obtener_servicio_atencion(
    sesion: Annotated[Session, Depends(obtener_sesion)],
) -> ServicioAtencionClinica:
    """Construye ServicioAtencionClinica con sus adaptadores SQLAlchemy."""
    return ServicioAtencionClinica(
        repo_consultas=RepositorioConsultasSQLAlchemy(sesion),
        lector_paciente=LectorPacienteConsultaSQLAlchemy(sesion),
        verificador_cuota=VerificadorCuotaSQLAlchemy(sesion),
    )


@router_agenda.get("", response_model=list[ElementoAgendaResponse])
def obtener_agenda_dia(
    medico_auth: Annotated[MedicoAutenticado, Depends(obtener_medico_actual)],
    servicio: Annotated[ServicioAtencionClinica, Depends(obtener_servicio_atencion)],
    fecha: Annotated[
        date | None, Query(description="Fecha YYYY-MM-DD en hora Ecuador (default: hoy)")
    ] = None,
) -> list[ElementoAgendaResponse]:
    """Devuelve las consultas programadas del día ordenadas por programada_para."""
    elementos = servicio.listar_agenda(MedicoId(medico_auth.id), fecha=fecha)
    return [ElementoAgendaResponse.desde_dominio(item) for item in elementos]


@router_consultas.post(
    "",
    response_model=ConsultaResponse,
    status_code=status.HTTP_201_CREATED,
)
def programar_consulta(
    cuerpo: ProgramarConsultaRequest,
    medico_auth: Annotated[MedicoAutenticado, Depends(obtener_medico_actual)],
    servicio: Annotated[ServicioAtencionClinica, Depends(obtener_servicio_atencion)],
) -> ConsultaResponse:
    """Programa una consulta para un paciente del médico autenticado."""
    datos = DatosProgramarConsulta(
        paciente_id=PacienteId(cuerpo.paciente_id),
        programada_para=cuerpo.programada_para,
        modo=cuerpo.modo,
        nota_clinica=cuerpo.nota_clinica,
    )
    consulta = servicio.programar_consulta(MedicoId(medico_auth.id), datos)
    return ConsultaResponse.desde_dominio(consulta)


@router_consultas.get("/activa", response_model=ConsultaResponse)
def obtener_consulta_activa(
    medico_auth: Annotated[MedicoAutenticado, Depends(obtener_medico_actual)],
    servicio: Annotated[ServicioAtencionClinica, Depends(obtener_servicio_atencion)],
) -> ConsultaResponse:
    """Devuelve la consulta activa actual del médico autenticado."""
    consulta = servicio.obtener_consulta_activa(MedicoId(medico_auth.id))
    return ConsultaResponse.desde_dominio(consulta)


@router_consultas.post(
    "/iniciar",
    response_model=ConsultaResponse,
    status_code=status.HTTP_201_CREATED,
)
def iniciar_consulta_directa(
    cuerpo: IniciarConsultaDirectaRequest,
    medico_auth: Annotated[MedicoAutenticado, Depends(obtener_medico_actual)],
    servicio: Annotated[ServicioAtencionClinica, Depends(obtener_servicio_atencion)],
) -> ConsultaResponse:
    """Crea e inicia una consulta validando consulta activa, consentimiento y cuota."""
    consulta = servicio.iniciar_consulta_directa(
        medico_id=MedicoId(medico_auth.id),
        paciente_id=PacienteId(cuerpo.paciente_id),
        modo=cuerpo.modo,
    )
    return ConsultaResponse.desde_dominio(consulta)


@router_consultas.get("/{consulta_id}", response_model=ConsultaResponse)
def obtener_consulta(
    consulta_id: UUID,
    medico_auth: Annotated[MedicoAutenticado, Depends(obtener_medico_actual)],
    servicio: Annotated[ServicioAtencionClinica, Depends(obtener_servicio_atencion)],
) -> ConsultaResponse:
    """Devuelve el estado actual de una consulta del médico autenticado."""
    consulta = servicio.obtener_consulta(MedicoId(medico_auth.id), ConsultaId(consulta_id))
    return ConsultaResponse.desde_dominio(consulta)


@router_consultas.post("/{consulta_id}/iniciar", response_model=ConsultaResponse)
def iniciar_consulta_programada(
    consulta_id: UUID,
    medico_auth: Annotated[MedicoAutenticado, Depends(obtener_medico_actual)],
    servicio: Annotated[ServicioAtencionClinica, Depends(obtener_servicio_atencion)],
    cuerpo: IniciarConsultaProgramadaRequest | None = None,
) -> ConsultaResponse:
    """Inicia una consulta programada pasando de programada a en_curso."""
    modo = cuerpo.modo if cuerpo is not None else None
    consulta = servicio.iniciar_consulta_programada(
        medico_id=MedicoId(medico_auth.id),
        consulta_id=ConsultaId(consulta_id),
        modo=modo,
    )
    return ConsultaResponse.desde_dominio(consulta)


@router_consultas.post("/{consulta_id}/dialogo", response_model=ConsultaResponse)
def pasar_consulta_a_dialogo(
    consulta_id: UUID,
    medico_auth: Annotated[MedicoAutenticado, Depends(obtener_medico_actual)],
    servicio: Annotated[ServicioAtencionClinica, Depends(obtener_servicio_atencion)],
) -> ConsultaResponse:
    """Pasa una consulta en_curso a en_dialogo (Diálogo de Cierre)."""
    consulta = servicio.pasar_a_dialogo(MedicoId(medico_auth.id), ConsultaId(consulta_id))
    return ConsultaResponse.desde_dominio(consulta)


@router_consultas.post("/{consulta_id}/cancelar", response_model=ConsultaResponse)
def cancelar_consulta(
    consulta_id: UUID,
    medico_auth: Annotated[MedicoAutenticado, Depends(obtener_medico_actual)],
    servicio: Annotated[ServicioAtencionClinica, Depends(obtener_servicio_atencion)],
) -> ConsultaResponse:
    """Cancela una consulta aún no guardada."""
    consulta = servicio.cancelar_consulta(MedicoId(medico_auth.id), ConsultaId(consulta_id))
    return ConsultaResponse.desde_dominio(consulta)


router_consultas.include_router(router_cierre)
