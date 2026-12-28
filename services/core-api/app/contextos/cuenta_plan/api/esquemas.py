"""Esquemas Pydantic de entrada y salida para Auth y perfil del médico."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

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
