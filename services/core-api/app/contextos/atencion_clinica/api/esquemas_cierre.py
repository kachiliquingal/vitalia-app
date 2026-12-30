"""Esquemas Pydantic del cierre clínico: resumen, receta, entrega y guardado atómico."""

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field

from app.contextos.atencion_clinica.dominio.puertos_cierre import ResultadoGuardadoAtomico
from app.contextos.atencion_clinica.dominio.receta import LineaReceta
from app.contextos.atencion_clinica.dominio.resumen_clinico import (
    IdiomaEntrega,
    OrigenDiagnostico,
    ResumenClinico,
)


class TurnoBorradorRequest(BaseModel):
    orden: int = Field(..., ge=1)
    hablante: str
    idioma: str
    texto: str = Field(..., min_length=1)


class GenerarBorradorRequest(BaseModel):
    """Payload enviado a POST /consultas/{id}/resumen/borrador."""

    turnos: list[TurnoBorradorRequest] = Field(..., min_length=1)
    idioma_entrega: IdiomaEntrega = IdiomaEntrega.ESPANOL
    signos_vitales: dict[str, Any] | None = None
    identificadores_paciente: dict[str, str | None] | None = None


class EditarResumenRequest(BaseModel):
    """Campos editables del resumen clínico."""

    motivo_sintomas: str | None = None
    diagnostico: str | None = None
    diagnostico_cie10: str | None = None
    diagnostico_origen: OrigenDiagnostico | None = None
    indicaciones: str | None = None
    idioma_entrega: IdiomaEntrega | None = None


class ResumenClinicoResponse(BaseModel):
    """Representación HTTP de public.resumenes_clinicos."""

    consulta_id: UUID
    borrador: dict[str, Any] | None = None
    motivo_sintomas: str | None = None
    diagnostico: str | None = None
    diagnostico_cie10: str | None = None
    diagnostico_origen: str | None = None
    indicaciones: str | None = None
    idioma_entrega: str
    entrega_texto: str | None = None
    resumen_confirmado_en: datetime | None = None
    alergias_confirmadas_en: datetime | None = None
    validacion_medica_completa: bool
    creado_en: datetime | None = None
    actualizado_en: datetime | None = None

    @classmethod
    def desde_dominio(cls, resumen: ResumenClinico) -> "ResumenClinicoResponse":
        return cls(
            consulta_id=resumen.consulta_id,
            borrador=dict(resumen.borrador) if resumen.borrador is not None else None,
            motivo_sintomas=resumen.motivo_sintomas,
            diagnostico=resumen.diagnostico,
            diagnostico_cie10=resumen.diagnostico_cie10,
            diagnostico_origen=(
                resumen.diagnostico_origen.value if resumen.diagnostico_origen else None
            ),
            indicaciones=resumen.indicaciones,
            idioma_entrega=resumen.idioma_entrega.value,
            entrega_texto=resumen.entrega_texto,
            resumen_confirmado_en=resumen.resumen_confirmado_en,
            alergias_confirmadas_en=resumen.alergias_confirmadas_en,
            validacion_medica_completa=resumen.validacion_medica_completa,
            creado_en=resumen.creado_en,
            actualizado_en=resumen.actualizado_en,
        )


class CrearRecetaItemRequest(BaseModel):
    """Payload para agregar una línea de medicamento a la receta."""

    medicamento: str = Field(..., min_length=1)
    concentracion: str | None = None
    via: str | None = None
    frecuencia: str = Field(..., min_length=1)
    duracion: str = Field(..., min_length=1)
    indicacion: str | None = None


class RecetaItemResponse(BaseModel):
    """Línea de receta persistida con banderas de alerta de alergia."""

    id: UUID
    consulta_id: UUID
    medicamento: str
    concentracion: str | None = None
    via: str | None = None
    frecuencia: str
    duracion: str
    indicacion: str | None = None
    alerta_alergia: bool
    alerta_aceptada_por_medico: bool
    creado_en: datetime | None = None

    @classmethod
    def desde_dominio(cls, linea: LineaReceta) -> "RecetaItemResponse":
        return cls(
            id=linea.id,
            consulta_id=linea.consulta_id,
            medicamento=linea.medicamento,
            concentracion=linea.concentracion,
            via=linea.via,
            frecuencia=linea.frecuencia,
            duracion=linea.duracion,
            indicacion=linea.indicacion,
            alerta_alergia=linea.alerta_alergia,
            alerta_aceptada_por_medico=linea.alerta_aceptada_por_medico,
            creado_en=linea.creado_en,
        )


class PrepararEntregaRequest(BaseModel):
    """Idioma destino para generar entrega_texto."""

    idioma_entrega: IdiomaEntrega = IdiomaEntrega.ESPANOL


class ResultadoGuardadoResponse(BaseModel):
    """Confirmación del guardado atómico de la consulta."""

    consulta_id: UUID
    estado: str = "guardada"
    guardada_en: datetime
    signos_validados: int
    consultas_completadas_hoy: int
    premio_otorgado: bool
    audio_purgado: int

    @classmethod
    def desde_resultado(cls, res: ResultadoGuardadoAtomico) -> "ResultadoGuardadoResponse":
        return cls(
            consulta_id=res.consulta_id,
            guardada_en=res.guardada_en,
            signos_validados=res.signos_validados,
            consultas_completadas_hoy=res.consultas_completadas_hoy,
            premio_otorgado=res.premio_otorgado,
            audio_purgado=res.audio_purgado,
        )
