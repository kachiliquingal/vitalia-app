"""Endpoints FastAPI de autenticación y perfil profesional del médico."""

from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.compartido.auth import MedicoAutenticado, obtener_medico_actual
from app.compartido.bd import obtener_sesion
from app.compartido.config import obtener_configuracion
from app.compartido.ids import MedicoId
from app.contextos.cuenta_plan.api.esquemas import (
    ActualizarPerfilMedicoRequest,
    CredencialesRequest,
    MedicoResponse,
    MensajeResponse,
    RecuperarContrasenaRequest,
    SesionAuthResponse,
    CuotaDiariaResponse,
)
from app.contextos.cuenta_plan.aplicacion.servicios import (
    DatosPerfilMedico,
    ServicioAuth,
    ServicioPerfilMedico,
)
from app.contextos.cuenta_plan.infraestructura.proveedor_supabase_auth import (
    ProveedorSupabaseAuth,
)
from app.contextos.cuenta_plan.infraestructura.repositorio_medicos import (
    RepositorioMedicosSQLAlchemy,
)
from app.contextos.cuenta_plan.api.esquemas import CuotaDiariaResponse
from app.contextos.cuenta_plan.aplicacion.cuota import ServicioCuotaDiaria
from app.contextos.cuenta_plan.infraestructura.repositorio_cuotas import (
    RepositorioCuotasSQLAlchemy,
)

router_auth = APIRouter(prefix="/auth", tags=["cuenta-plan"])
router_medicos = APIRouter(prefix="/medicos", tags=["cuenta-plan"])
router_cuota = APIRouter(prefix="/cuota", tags=["cuenta-plan"])


def obtener_servicio_auth() -> ServicioAuth:
    """Construye ServicioAuth con el adaptador de Supabase Auth."""
    return ServicioAuth(ProveedorSupabaseAuth(obtener_configuracion()))


def obtener_servicio_perfil(
    sesion: Annotated[Session, Depends(obtener_sesion)],
) -> ServicioPerfilMedico:
    """Construye ServicioPerfilMedico con el repositorio SQLAlchemy."""
    return ServicioPerfilMedico(RepositorioMedicosSQLAlchemy(sesion))


@router_auth.post(
    "/registro",
    response_model=SesionAuthResponse,
    status_code=status.HTTP_201_CREATED,
)
def registrar_cuenta(
    cuerpo: CredencialesRequest,
    servicio: Annotated[ServicioAuth, Depends(obtener_servicio_auth)],
) -> SesionAuthResponse:
    """Registra una nueva cuenta de médico en Supabase Auth."""
    sesion = servicio.registrar(cuerpo.email, cuerpo.password)
    return SesionAuthResponse.desde_dominio(sesion)


@router_auth.post("/login", response_model=SesionAuthResponse)
def iniciar_sesion(
    cuerpo: CredencialesRequest,
    servicio: Annotated[ServicioAuth, Depends(obtener_servicio_auth)],
) -> SesionAuthResponse:
    """Inicia sesión con correo y contraseña y devuelve el JWT de Supabase."""
    sesion = servicio.iniciar_sesion(cuerpo.email, cuerpo.password)
    return SesionAuthResponse.desde_dominio(sesion)


@router_auth.post("/recuperar", response_model=MensajeResponse)
def recuperar_contrasena(
    cuerpo: RecuperarContrasenaRequest,
    servicio: Annotated[ServicioAuth, Depends(obtener_servicio_auth)],
) -> MensajeResponse:
    """Envía el correo de recuperación de contraseña vía Supabase Auth."""
    servicio.recuperar_contrasena(cuerpo.email)
    return MensajeResponse(
        mensaje="Si el correo está registrado, se enviaron las instrucciones de recuperación."
    )


@router_medicos.get("/me", response_model=MedicoResponse)
def obtener_mi_perfil(
    medico_auth: Annotated[MedicoAutenticado, Depends(obtener_medico_actual)],
    servicio: Annotated[ServicioPerfilMedico, Depends(obtener_servicio_perfil)],
) -> MedicoResponse:
    """Devuelve el perfil profesional del médico autenticado."""
    medico = servicio.obtener_perfil(MedicoId(medico_auth.id))
    return MedicoResponse.desde_dominio(medico)


@router_medicos.put("/me", response_model=MedicoResponse)
def actualizar_mi_perfil(
    cuerpo: ActualizarPerfilMedicoRequest,
    medico_auth: Annotated[MedicoAutenticado, Depends(obtener_medico_actual)],
    servicio: Annotated[ServicioPerfilMedico, Depends(obtener_servicio_perfil)],
) -> MedicoResponse:
    """Crea o actualiza el perfil profesional y la pausa de silencio del médico."""
    datos = DatosPerfilMedico(
        nombres=cuerpo.nombres,
        cedula=cuerpo.cedula,
        registro_msp=cuerpo.registro_msp,
        especialidad=cuerpo.especialidad,
        centro_salud=cuerpo.centro_salud,
        pausa_silencio_seg=cuerpo.pausa_silencio_seg,
        onboarding_completo=cuerpo.onboarding_completo,
    )
    medico = servicio.guardar_perfil(MedicoId(medico_auth.id), datos)
    return MedicoResponse.desde_dominio(medico)

def obtener_servicio_cuota(
    sesion: Annotated[Session, Depends(obtener_sesion)],
) -> ServicioCuotaDiaria:
    """Construye ServicioCuotaDiaria con el repositorio SQLAlchemy."""
    return ServicioCuotaDiaria(RepositorioCuotasSQLAlchemy(sesion))


@router_cuota.get("", response_model=CuotaDiariaResponse)
def obtener_mi_cuota(
    medico_auth: Annotated[MedicoAutenticado, Depends(obtener_medico_actual)],
    servicio: Annotated[ServicioCuotaDiaria, Depends(obtener_servicio_cuota)],
) -> CuotaDiariaResponse:
    """Devuelve la cuota diaria del médico en zona horaria America/Guayaquil."""
    cuota = servicio.obtener_cuota(MedicoId(medico_auth.id))
    return CuotaDiariaResponse.desde_dominio(cuota)
