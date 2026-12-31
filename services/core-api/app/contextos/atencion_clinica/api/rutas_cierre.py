"""Endpoints FastAPI del cierre clínico (resumen, receta, entrega y guardado atómico)."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.compartido.auth import MedicoAutenticado, obtener_medico_actual
from app.compartido.bd import obtener_sesion
from app.compartido.config import obtener_configuracion
from app.compartido.ids import ConsultaId, MedicoId
from app.contextos.atencion_clinica.api.esquemas_cierre import (
    CrearRecetaItemRequest,
    EditarResumenRequest,
    GenerarBorradorRequest,
    PrepararEntregaRequest,
    RecetaItemResponse,
    ResultadoGuardadoResponse,
    ResumenClinicoResponse,
)
from app.contextos.atencion_clinica.aplicacion.servicio_cierre import (
    DatosCrearRecetaItem,
    DatosEditarResumen,
    ServicioCierreClinico,
)
from app.contextos.atencion_clinica.infraestructura.cliente_ia_cierre import (
    ClienteIACierreHTTP,
    PurgadorAudioRedis,
)
from app.contextos.atencion_clinica.infraestructura.repositorio_cierre import (
    LectorAlergiasPacienteSQLAlchemy,
    LectorIdentificadoresPacienteSQLAlchemy,
    RepositorioRecetaSQLAlchemy,
    RepositorioResumenesSQLAlchemy,
    UnidadGuardadoConsultaSQLAlchemy,
)
from app.contextos.atencion_clinica.infraestructura.repositorio_consultas import (
    RepositorioConsultasSQLAlchemy,
)

router_cierre = APIRouter(tags=["atencion-clinica"])


def obtener_servicio_cierre(
    sesion: Annotated[Session, Depends(obtener_sesion)],
) -> ServicioCierreClinico:
    """Construye ServicioCierreClinico con SQLAlchemy, HTTP IA y purga Redis."""
    config = obtener_configuracion()
    return ServicioCierreClinico(
        repo_consultas=RepositorioConsultasSQLAlchemy(sesion),
        repo_resumenes=RepositorioResumenesSQLAlchemy(sesion),
        repo_receta=RepositorioRecetaSQLAlchemy(sesion),
        lector_alergias=LectorAlergiasPacienteSQLAlchemy(sesion),
        cliente_ia=ClienteIACierreHTTP.desde_configuracion(config),
        purgador_audio=PurgadorAudioRedis.desde_configuracion(config),
        unidad_guardado=UnidadGuardadoConsultaSQLAlchemy(sesion),
        lector_identificadores=LectorIdentificadoresPacienteSQLAlchemy(sesion),
    )


@router_cierre.get("/{consulta_id}/resumen", response_model=ResumenClinicoResponse)
def obtener_resumen_consulta(
    consulta_id: UUID,
    medico_auth: Annotated[MedicoAutenticado, Depends(obtener_medico_actual)],
    servicio: Annotated[ServicioCierreClinico, Depends(obtener_servicio_cierre)],
) -> ResumenClinicoResponse:
    resumen = servicio.obtener_resumen(MedicoId(medico_auth.id), ConsultaId(consulta_id))
    return ResumenClinicoResponse.desde_dominio(resumen)


@router_cierre.post(
    "/{consulta_id}/resumen/borrador",
    response_model=ResumenClinicoResponse,
    status_code=status.HTTP_201_CREATED,
)
def generar_borrador_resumen(
    consulta_id: UUID,
    cuerpo: GenerarBorradorRequest,
    medico_auth: Annotated[MedicoAutenticado, Depends(obtener_medico_actual)],
    servicio: Annotated[ServicioCierreClinico, Depends(obtener_servicio_cierre)],
) -> ResumenClinicoResponse:
    resumen = servicio.generar_borrador(
        medico_id=MedicoId(medico_auth.id),
        consulta_id=ConsultaId(consulta_id),
        payload_ia=cuerpo.model_dump(mode="json", exclude_none=True),
    )
    return ResumenClinicoResponse.desde_dominio(resumen)


@router_cierre.put("/{consulta_id}/resumen", response_model=ResumenClinicoResponse)
def editar_resumen_consulta(
    consulta_id: UUID,
    cuerpo: EditarResumenRequest,
    medico_auth: Annotated[MedicoAutenticado, Depends(obtener_medico_actual)],
    servicio: Annotated[ServicioCierreClinico, Depends(obtener_servicio_cierre)],
) -> ResumenClinicoResponse:
    datos = DatosEditarResumen(
        motivo_sintomas=cuerpo.motivo_sintomas,
        diagnostico=cuerpo.diagnostico,
        diagnostico_cie10=cuerpo.diagnostico_cie10,
        diagnostico_origen=cuerpo.diagnostico_origen,
        indicaciones=cuerpo.indicaciones,
        idioma_entrega=cuerpo.idioma_entrega,
    )
    resumen = servicio.editar_resumen(
        medico_id=MedicoId(medico_auth.id),
        consulta_id=ConsultaId(consulta_id),
        datos=datos,
    )
    return ResumenClinicoResponse.desde_dominio(resumen)


@router_cierre.post("/{consulta_id}/resumen/confirmar", response_model=ResumenClinicoResponse)
def confirmar_resumen_paso1(
    consulta_id: UUID,
    medico_auth: Annotated[MedicoAutenticado, Depends(obtener_medico_actual)],
    servicio: Annotated[ServicioCierreClinico, Depends(obtener_servicio_cierre)],
) -> ResumenClinicoResponse:
    resumen = servicio.confirmar_resumen(
        medico_id=MedicoId(medico_auth.id),
        consulta_id=ConsultaId(consulta_id),
    )
    return ResumenClinicoResponse.desde_dominio(resumen)


@router_cierre.post(
    "/{consulta_id}/resumen/confirmar-alergias",
    response_model=ResumenClinicoResponse,
)
def confirmar_alergias_paso2(
    consulta_id: UUID,
    medico_auth: Annotated[MedicoAutenticado, Depends(obtener_medico_actual)],
    servicio: Annotated[ServicioCierreClinico, Depends(obtener_servicio_cierre)],
) -> ResumenClinicoResponse:
    resumen = servicio.confirmar_alergias(
        medico_id=MedicoId(medico_auth.id),
        consulta_id=ConsultaId(consulta_id),
    )
    return ResumenClinicoResponse.desde_dominio(resumen)


@router_cierre.get("/{consulta_id}/receta", response_model=list[RecetaItemResponse])
def listar_receta_consulta(
    consulta_id: UUID,
    medico_auth: Annotated[MedicoAutenticado, Depends(obtener_medico_actual)],
    servicio: Annotated[ServicioCierreClinico, Depends(obtener_servicio_cierre)],
) -> list[RecetaItemResponse]:
    lineas = servicio.listar_receta(MedicoId(medico_auth.id), ConsultaId(consulta_id))
    return [RecetaItemResponse.desde_dominio(item) for item in lineas]


@router_cierre.post(
    "/{consulta_id}/receta",
    response_model=RecetaItemResponse,
    status_code=status.HTTP_201_CREATED,
)
def agregar_receta_item(
    consulta_id: UUID,
    cuerpo: CrearRecetaItemRequest,
    medico_auth: Annotated[MedicoAutenticado, Depends(obtener_medico_actual)],
    servicio: Annotated[ServicioCierreClinico, Depends(obtener_servicio_cierre)],
) -> RecetaItemResponse:
    datos = DatosCrearRecetaItem(
        medicamento=cuerpo.medicamento,
        concentracion=cuerpo.concentracion,
        via=cuerpo.via,
        frecuencia=cuerpo.frecuencia,
        duracion=cuerpo.duracion,
        indicacion=cuerpo.indicacion,
    )
    linea = servicio.agregar_linea_receta(
        medico_id=MedicoId(medico_auth.id),
        consulta_id=ConsultaId(consulta_id),
        datos=datos,
    )
    return RecetaItemResponse.desde_dominio(linea)


@router_cierre.post(
    "/{consulta_id}/receta/{item_id}/aceptar-alerta",
    response_model=RecetaItemResponse,
)
def aceptar_alerta_receta_item(
    consulta_id: UUID,
    item_id: UUID,
    medico_auth: Annotated[MedicoAutenticado, Depends(obtener_medico_actual)],
    servicio: Annotated[ServicioCierreClinico, Depends(obtener_servicio_cierre)],
) -> RecetaItemResponse:
    linea = servicio.aceptar_alerta_receta(
        medico_id=MedicoId(medico_auth.id),
        consulta_id=ConsultaId(consulta_id),
        item_id=item_id,
    )
    return RecetaItemResponse.desde_dominio(linea)


@router_cierre.delete(
    "/{consulta_id}/receta/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def eliminar_receta_item(
    consulta_id: UUID,
    item_id: UUID,
    medico_auth: Annotated[MedicoAutenticado, Depends(obtener_medico_actual)],
    servicio: Annotated[ServicioCierreClinico, Depends(obtener_servicio_cierre)],
) -> None:
    servicio.eliminar_linea_receta(
        medico_id=MedicoId(medico_auth.id),
        consulta_id=ConsultaId(consulta_id),
        item_id=item_id,
    )


@router_cierre.post("/{consulta_id}/entrega", response_model=ResumenClinicoResponse)
def preparar_entrega_consulta(
    consulta_id: UUID,
    cuerpo: PrepararEntregaRequest,
    medico_auth: Annotated[MedicoAutenticado, Depends(obtener_medico_actual)],
    servicio: Annotated[ServicioCierreClinico, Depends(obtener_servicio_cierre)],
) -> ResumenClinicoResponse:
    resumen = servicio.preparar_entrega_hablada(
        medico_id=MedicoId(medico_auth.id),
        consulta_id=ConsultaId(consulta_id),
        idioma_entrega=cuerpo.idioma_entrega,
    )
    return ResumenClinicoResponse.desde_dominio(resumen)


@router_cierre.post("/{consulta_id}/guardar", response_model=ResultadoGuardadoResponse)
def guardar_consulta_atomica(
    consulta_id: UUID,
    medico_auth: Annotated[MedicoAutenticado, Depends(obtener_medico_actual)],
    servicio: Annotated[ServicioCierreClinico, Depends(obtener_servicio_cierre)],
) -> ResultadoGuardadoResponse:
    resultado = servicio.guardar_consulta_transaccional(
        medico_id=MedicoId(medico_auth.id),
        consulta_id=ConsultaId(consulta_id),
    )
    return ResultadoGuardadoResponse.desde_resultado(resultado)
