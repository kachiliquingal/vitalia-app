"""Esquemas Pydantic de entrada y salida para Agenda y Consultas."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.contextos.atencion_clinica.dominio.consulta import Consulta, ModoConsulta
from app.contextos.atencion_clinica.dominio.puertos import ElementoAgenda


class ProgramarConsultaRequest(BaseModel):
    """Cuerpo para agendar una consulta."""

    paciente_id: UUID
    programada_para: datetime
    modo: ModoConsulta | None = None
    nota_clinica: str | None = None


class IniciarConsultaProgramadaRequest(BaseModel):
    """Opciones al iniciar una consulta ya programada en agenda."""

    modo: ModoConsulta | None = None


class IniciarConsultaDirectaRequest(BaseModel):
    """Cuerpo para iniciar una consulta al instante desde la ficha del paciente."""

    paciente_id: UUID
    modo: ModoConsulta | None = None


class ConsultaResponse(BaseModel):
    """Representación pública de una consulta."""

    id: UUID
    medico_id: UUID
    paciente_id: UUID
    estado: str
    modo: str
    programada_para: datetime | None = None
    iniciada_en: datetime | None = None
    guardada_en: datetime | None = None
    nota_clinica: str | None = None
    creado_en: datetime | None = None

    @classmethod
    def desde_dominio(cls, consulta: Consulta) -> "ConsultaResponse":
        return cls(
            id=consulta.id,
            medico_id=consulta.medico_id,
            paciente_id=consulta.paciente_id,
            estado=consulta.estado.value,
            modo=consulta.modo.value,
            programada_para=consulta.programada_para,
            iniciada_en=consulta.iniciada_en,
            guardada_en=consulta.guardada_en,
            nota_clinica=consulta.nota_clinica,
            creado_en=consulta.creado_en,
        )


class ElementoAgendaResponse(BaseModel):
    """Tarjeta de consulta programada dentro de GET /agenda."""

    consulta_id: UUID
    paciente_id: UUID
    paciente_nombres: str
    paciente_numero_hc: str
    paciente_idioma: str = Field(..., examples=["kichwa"])
    estado: str
    modo: str
    programada_para: datetime

    @classmethod
    def desde_dominio(cls, item: ElementoAgenda) -> "ElementoAgendaResponse":
        return cls(
            consulta_id=item.consulta_id,
            paciente_id=item.paciente_id,
            paciente_nombres=item.paciente_nombres,
            paciente_numero_hc=item.paciente_numero_hc,
            paciente_idioma=item.paciente_idioma,
            estado=item.estado,
            modo=item.modo,
            programada_para=item.programada_para,
        )
