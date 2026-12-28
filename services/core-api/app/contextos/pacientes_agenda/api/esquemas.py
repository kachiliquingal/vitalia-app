"""Esquemas Pydantic de entrada y salida para Pacientes, Antecedentes y Expediente."""

from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.contextos.pacientes_agenda.dominio.antecedente import (
    Antecedente,
    SeveridadAntecedente,
    TipoAntecedente,
)
from app.contextos.pacientes_agenda.dominio.expediente import (
    ConsultaExpediente,
    ExpedientePaciente,
)
from app.contextos.pacientes_agenda.dominio.paciente import IdiomaTipo, Paciente, SexoTipo


class CrearPacienteRequest(BaseModel):
    """Datos para registrar un paciente con consentimiento obligatorio de audio."""

    nombres: str = Field(..., examples=["Rosa María Farinango"])
    cedula: str = Field(..., examples=["1709123457"])
    fecha_nacimiento: date = Field(..., examples=["1978-05-14"])
    sexo: SexoTipo
    idioma: IdiomaTipo = Field(default=IdiomaTipo.ESPANOL)
    telefono_emergencia: str | None = None
    grupo_sanguineo: str | None = None
    peso_kg: float | None = None
    talla_m: float | None = None
    consentimiento_audio: bool = Field(..., examples=[True])
    consentimiento_audio_en: datetime | None = None


class ActualizarPacienteRequest(BaseModel):
    """Datos editables de un paciente existente."""

    nombres: str
    cedula: str
    fecha_nacimiento: date
    sexo: SexoTipo
    idioma: IdiomaTipo = Field(default=IdiomaTipo.ESPANOL)
    telefono_emergencia: str | None = None
    grupo_sanguineo: str | None = None
    peso_kg: float | None = None
    talla_m: float | None = None


class PacienteResponse(BaseModel):
    """Representación pública de un paciente."""

    id: UUID
    numero_hc: str | None = None
    nombres: str
    cedula: str
    fecha_nacimiento: date
    edad_anios: int
    sexo: str
    idioma: str
    telefono_emergencia: str | None = None
    grupo_sanguineo: str | None = None
    peso_kg: float | None = None
    talla_m: float | None = None
    consentimiento_audio: bool
    consentimiento_audio_en: datetime | None = None
    creado_en: datetime | None = None

    @classmethod
    def desde_dominio(cls, paciente: Paciente) -> "PacienteResponse":
        return cls(
            id=paciente.id,
            numero_hc=paciente.numero_hc,
            nombres=paciente.nombres,
            cedula=paciente.cedula,
            fecha_nacimiento=paciente.fecha_nacimiento,
            edad_anios=paciente.edad_anios,
            sexo=paciente.sexo.value,
            idioma=paciente.idioma.value,
            telefono_emergencia=paciente.telefono_emergencia,
            grupo_sanguineo=paciente.grupo_sanguineo,
            peso_kg=paciente.peso_kg,
            talla_m=paciente.talla_m,
            consentimiento_audio=paciente.consentimiento_audio,
            consentimiento_audio_en=paciente.consentimiento_audio_en,
            creado_en=paciente.creado_en,
        )


class CrearAntecedenteRequest(BaseModel):
    """Cuerpo para registrar una alergia, enfermedad crónica o medicación habitual."""

    tipo: TipoAntecedente
    descripcion: str = Field(..., examples=["Penicilina"])
    severidad: SeveridadAntecedente | None = None


class AntecedenteResponse(BaseModel):
    """Antecedente clínico del paciente."""

    id: UUID
    paciente_id: UUID
    tipo: str
    descripcion: str
    severidad: str | None = None
    activo: bool
    creado_en: datetime | None = None

    @classmethod
    def desde_dominio(cls, antecedente: Antecedente) -> "AntecedenteResponse":
        return cls(
            id=antecedente.id,
            paciente_id=antecedente.paciente_id,
            tipo=antecedente.tipo.value,
            descripcion=antecedente.descripcion,
            severidad=antecedente.severidad.value if antecedente.severidad else None,
            activo=antecedente.activo,
            creado_en=antecedente.creado_en,
        )


class ConsultaExpedienteResponse(BaseModel):
    """Resumen de una consulta guardada en el expediente del paciente."""

    consulta_id: UUID
    estado: str
    modo: str | None = None
    programada_para: datetime | None = None
    guardada_en: datetime | None = None
    motivo_sintomas: str | None = None
    diagnostico: str | None = None
    diagnostico_cie10: str | None = None
    indicaciones: str | None = None

    @classmethod
    def desde_dominio(cls, consulta: ConsultaExpediente) -> "ConsultaExpedienteResponse":
        return cls(
            consulta_id=consulta.consulta_id,
            estado=consulta.estado,
            modo=consulta.modo,
            programada_para=consulta.programada_para,
            guardada_en=consulta.guardada_en,
            motivo_sintomas=consulta.motivo_sintomas,
            diagnostico=consulta.diagnostico,
            diagnostico_cie10=consulta.diagnostico_cie10,
            indicaciones=consulta.indicaciones,
        )


class ExpedientePacienteResponse(BaseModel):
    """Expediente clínico consolidado del paciente."""

    paciente: PacienteResponse
    antecedentes: list[AntecedenteResponse]
    consultas: list[ConsultaExpedienteResponse]

    @classmethod
    def desde_dominio(cls, expediente: ExpedientePaciente) -> "ExpedientePacienteResponse":
        return cls(
            paciente=PacienteResponse.desde_dominio(expediente.paciente),
            antecedentes=[AntecedenteResponse.desde_dominio(a) for a in expediente.antecedentes],
            consultas=[ConsultaExpedienteResponse.desde_dominio(c) for c in expediente.consultas],
        )
