"""Endpoints FastAPI de Pacientes, Antecedentes y Expediente Clínico."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.compartido.auth import MedicoAutenticado, obtener_medico_actual
from app.compartido.bd import obtener_sesion
from app.compartido.ids import MedicoId, PacienteId
from app.contextos.pacientes_agenda.api.esquemas import (
    ActualizarPacienteRequest,
    AntecedenteResponse,
    CrearAntecedenteRequest,
    CrearPacienteRequest,
    ExpedientePacienteResponse,
    PacienteResponse,
)
from app.contextos.pacientes_agenda.aplicacion.servicios import (
    DatosActualizarPaciente,
    DatosCrearAntecedente,
    DatosCrearPaciente,
    ServicioPacientes,
)
from app.contextos.pacientes_agenda.infraestructura.lector_expediente import (
    LectorHistorialConsultasSQLAlchemy,
)
from app.contextos.pacientes_agenda.infraestructura.repositorio_pacientes import (
    RepositorioAntecedentesSQLAlchemy,
    RepositorioPacientesSQLAlchemy,
)

router_pacientes = APIRouter(prefix="/pacientes", tags=["pacientes-agenda"])


def obtener_servicio_pacientes(
    sesion: Annotated[Session, Depends(obtener_sesion)],
) -> ServicioPacientes:
    """Construye ServicioPacientes con sus repositorios SQLAlchemy."""
    return ServicioPacientes(
        repo_pacientes=RepositorioPacientesSQLAlchemy(sesion),
        repo_antecedentes=RepositorioAntecedentesSQLAlchemy(sesion),
        lector_historial=LectorHistorialConsultasSQLAlchemy(sesion),
    )


@router_pacientes.post(
    "",
    response_model=PacienteResponse,
    status_code=status.HTTP_201_CREATED,
)
def crear_paciente(
    cuerpo: CrearPacienteRequest,
    medico_auth: Annotated[MedicoAutenticado, Depends(obtener_medico_actual)],
    servicio: Annotated[ServicioPacientes, Depends(obtener_servicio_pacientes)],
) -> PacienteResponse:
    """Registra un paciente exigiendo cédula válida y consentimiento de audio."""
    datos = DatosCrearPaciente(
        nombres=cuerpo.nombres,
        cedula=cuerpo.cedula,
        fecha_nacimiento=cuerpo.fecha_nacimiento,
        sexo=cuerpo.sexo,
        idioma=cuerpo.idioma,
        telefono_emergencia=cuerpo.telefono_emergencia,
        grupo_sanguineo=cuerpo.grupo_sanguineo,
        peso_kg=cuerpo.peso_kg,
        talla_m=cuerpo.talla_m,
        consentimiento_audio=cuerpo.consentimiento_audio,
        consentimiento_audio_en=cuerpo.consentimiento_audio_en,
    )
    paciente = servicio.crear_paciente(MedicoId(medico_auth.id), datos)
    return PacienteResponse.desde_dominio(paciente)


@router_pacientes.get("", response_model=list[PacienteResponse])
def listar_pacientes(
    medico_auth: Annotated[MedicoAutenticado, Depends(obtener_medico_actual)],
    servicio: Annotated[ServicioPacientes, Depends(obtener_servicio_pacientes)],
    q: Annotated[str | None, Query(description="Buscar por nombre, cédula o HC")] = None,
) -> list[PacienteResponse]:
    """Lista los pacientes del médico autenticado con búsqueda opcional."""
    pacientes = servicio.listar_pacientes(MedicoId(medico_auth.id), busqueda=q)
    return [PacienteResponse.desde_dominio(p) for p in pacientes]


@router_pacientes.get("/{paciente_id}", response_model=PacienteResponse)
def obtener_paciente(
    paciente_id: UUID,
    medico_auth: Annotated[MedicoAutenticado, Depends(obtener_medico_actual)],
    servicio: Annotated[ServicioPacientes, Depends(obtener_servicio_pacientes)],
) -> PacienteResponse:
    """Devuelve el detalle de un paciente del médico autenticado."""
    paciente = servicio.obtener_paciente(MedicoId(medico_auth.id), PacienteId(paciente_id))
    return PacienteResponse.desde_dominio(paciente)


@router_pacientes.put("/{paciente_id}", response_model=PacienteResponse)
def actualizar_paciente(
    paciente_id: UUID,
    cuerpo: ActualizarPacienteRequest,
    medico_auth: Annotated[MedicoAutenticado, Depends(obtener_medico_actual)],
    servicio: Annotated[ServicioPacientes, Depends(obtener_servicio_pacientes)],
) -> PacienteResponse:
    """Actualiza los datos editables de un paciente del médico autenticado."""
    datos = DatosActualizarPaciente(
        nombres=cuerpo.nombres,
        cedula=cuerpo.cedula,
        fecha_nacimiento=cuerpo.fecha_nacimiento,
        sexo=cuerpo.sexo,
        idioma=cuerpo.idioma,
        telefono_emergencia=cuerpo.telefono_emergencia,
        grupo_sanguineo=cuerpo.grupo_sanguineo,
        peso_kg=cuerpo.peso_kg,
        talla_m=cuerpo.talla_m,
    )
    paciente = servicio.actualizar_paciente(
        MedicoId(medico_auth.id), PacienteId(paciente_id), datos
    )
    return PacienteResponse.desde_dominio(paciente)


@router_pacientes.get("/{paciente_id}/antecedentes", response_model=list[AntecedenteResponse])
def listar_antecedentes(
    paciente_id: UUID,
    medico_auth: Annotated[MedicoAutenticado, Depends(obtener_medico_actual)],
    servicio: Annotated[ServicioPacientes, Depends(obtener_servicio_pacientes)],
    solo_activos: bool = True,
) -> list[AntecedenteResponse]:
    """Lista los antecedentes clínicos de un paciente del médico autenticado."""
    antecedentes = servicio.listar_antecedentes(
        MedicoId(medico_auth.id),
        PacienteId(paciente_id),
        solo_activos=solo_activos,
    )
    return [AntecedenteResponse.desde_dominio(a) for a in antecedentes]


@router_pacientes.post(
    "/{paciente_id}/antecedentes",
    response_model=AntecedenteResponse,
    status_code=status.HTTP_201_CREATED,
)
def agregar_antecedente(
    paciente_id: UUID,
    cuerpo: CrearAntecedenteRequest,
    medico_auth: Annotated[MedicoAutenticado, Depends(obtener_medico_actual)],
    servicio: Annotated[ServicioPacientes, Depends(obtener_servicio_pacientes)],
) -> AntecedenteResponse:
    """Registra una alergia, enfermedad crónica o medicación habitual."""
    datos = DatosCrearAntecedente(
        tipo=cuerpo.tipo,
        descripcion=cuerpo.descripcion,
        severidad=cuerpo.severidad,
    )
    antecedente = servicio.agregar_antecedente(
        MedicoId(medico_auth.id), PacienteId(paciente_id), datos
    )
    return AntecedenteResponse.desde_dominio(antecedente)


@router_pacientes.delete(
    "/{paciente_id}/antecedentes/{antecedente_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def desactivar_antecedente(
    paciente_id: UUID,
    antecedente_id: UUID,
    medico_auth: Annotated[MedicoAutenticado, Depends(obtener_medico_actual)],
    servicio: Annotated[ServicioPacientes, Depends(obtener_servicio_pacientes)],
) -> Response:
    """Desactiva un antecedente clínico conservando trazabilidad."""
    servicio.desactivar_antecedente(
        MedicoId(medico_auth.id), PacienteId(paciente_id), antecedente_id
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router_pacientes.get("/{paciente_id}/expediente", response_model=ExpedientePacienteResponse)
def obtener_expediente(
    paciente_id: UUID,
    medico_auth: Annotated[MedicoAutenticado, Depends(obtener_medico_actual)],
    servicio: Annotated[ServicioPacientes, Depends(obtener_servicio_pacientes)],
) -> ExpedientePacienteResponse:
    """Devuelve perfil, antecedentes activos y consultas guardadas del paciente."""
    expediente = servicio.obtener_expediente(MedicoId(medico_auth.id), PacienteId(paciente_id))
    return ExpedientePacienteResponse.desde_dominio(expediente)
