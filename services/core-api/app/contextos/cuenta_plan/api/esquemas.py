"""Esquemas Pydantic de entrada y salida para Auth y perfil del médico."""

from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.contextos.cuenta_plan.dominio.cuota import CuotaDiaria
from app.contextos.cuenta_plan.dominio.medico import Medico
from app.contextos.cuenta_plan.dominio.puertos import SesionAuth


class CredencialesRequest(BaseModel):
    """Cuerpo para registro o inicio de sesión."""

    email: str = Field(..., examples=["maria.quishpe@vitalia.ec"])
    password: str = Field(..., min_length=1)


class RecuperarContrasenaRequest(BaseModel):
    """Cuerpo para solicitar recuperación de contraseña."""

    email: str = Field(..., examples=["maria.quishpe@vitalia.ec"])


class SesionAuthResponse(BaseModel):
    """Respuesta estándar de registro o login con JWT de Supabase."""

    medico_id: UUID
    email: str
    access_token: str | None = None
    refresh_token: str | None = None
    expires_in: int | None = None

    @classmethod
    def desde_dominio(cls, sesion: SesionAuth) -> "SesionAuthResponse":
        return cls(
            medico_id=sesion.medico_id,
            email=sesion.email,
            access_token=sesion.access_token,
            refresh_token=sesion.refresh_token,
            expires_in=sesion.expires_in,
        )


class MensajeResponse(BaseModel):
    """Respuesta simple de confirmación."""

    mensaje: str


class ActualizarPerfilMedicoRequest(BaseModel):
    """Datos editables del perfil profesional del médico."""

    nombres: str = Field(..., examples=["Dra. María Elena Quishpe"])
    cedula: str = Field(..., examples=["1710034065"])
    registro_msp: str = Field(..., examples=["MSP-2026-001"])
    especialidad: str = Field(..., examples=["Medicina Familiar"])
    centro_salud: str = Field(..., examples=["Centro de Salud Cayambe"])
    pausa_silencio_seg: int = Field(default=3, examples=[3])
    onboarding_completo: bool = Field(default=False)


class MedicoResponse(BaseModel):
    """Perfil profesional del médico autenticado."""

    id: UUID
    nombres: str
    cedula: str
    registro_msp: str
    especialidad: str
    centro_salud: str
    plan: str
    plan_vence_en: datetime | None = None
    pausa_silencio_seg: int
    onboarding_completo: bool
    creado_en: datetime | None = None

    @classmethod
    def desde_dominio(cls, medico: Medico) -> "MedicoResponse":
        return cls(
            id=medico.id,
            nombres=medico.nombres,
            cedula=medico.cedula,
            registro_msp=medico.registro_msp,
            especialidad=medico.especialidad,
            centro_salud=medico.centro_salud,
            plan=medico.plan.value,
            plan_vence_en=medico.plan_vence_en,
            pausa_silencio_seg=medico.pausa_silencio_seg,
            onboarding_completo=medico.onboarding_completo,
            creado_en=medico.creado_en,
        )


class CuotaDiariaResponse(BaseModel):
    """Estado de cuota diaria del médico en zona horaria America/Guayaquil."""

    fecha: date
    plan: str
    consultas_completadas: int
    limite_diario: int | None = None
    consultas_restantes: int | None = None
    premio_otorgado: bool
    bloqueada: bool
    se_reinicia_en: datetime

    @classmethod
    def desde_dominio(cls, cuota: CuotaDiaria) -> "CuotaDiariaResponse":
        return cls(
            fecha=cuota.fecha,
            plan=cuota.plan.value,
            consultas_completadas=cuota.consultas_completadas,
            limite_diario=cuota.limite_diario,
            consultas_restantes=cuota.consultas_restantes,
            premio_otorgado=cuota.premio_otorgado,
            bloqueada=cuota.bloqueada,
            se_reinicia_en=cuota.se_reinicia_en,
        )
