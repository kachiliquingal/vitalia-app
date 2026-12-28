"""Casos de uso del contexto Cuenta y Plan."""

from dataclasses import dataclass

from app.compartido.errores import ConflictoError, NoEncontradoError, ReglaNegocioError
from app.compartido.ids import MedicoId
from app.contextos.cuenta_plan.dominio.medico import Medico
from app.contextos.cuenta_plan.dominio.puertos import (
    ProveedorAuthPort,
    RepositorioMedicos,
    SesionAuth,
)


@dataclass(frozen=True)
class DatosPerfilMedico:
    """Datos de entrada para crear o actualizar el perfil profesional del médico."""

    nombres: str
    cedula: str
    registro_msp: str
    especialidad: str
    centro_salud: str
    pausa_silencio_seg: int = 3
    onboarding_completo: bool = False


class ServicioAuth:
    """Orquesta registro, inicio de sesión y recuperación de contraseña."""

    def __init__(self, proveedor_auth: ProveedorAuthPort) -> None:
        self._auth = proveedor_auth

    def registrar(self, email: str, password: str) -> SesionAuth:
        correo = _validar_correo(email)
        _validar_password(password)
        return self._auth.registrar(correo, password)

    def iniciar_sesion(self, email: str, password: str) -> SesionAuth:
        correo = _validar_correo(email)
        if not password:
            raise ReglaNegocioError("La contraseña es obligatoria.", codigo="password_invalida")
        return self._auth.iniciar_sesion(correo, password)

    def recuperar_contrasena(self, email: str) -> None:
        correo = _validar_correo(email)
        self._auth.recuperar_contrasena(correo)


class ServicioPerfilMedico:
    """Orquesta la consulta y actualización del perfil profesional en public.medicos."""

    def __init__(self, repo_medicos: RepositorioMedicos) -> None:
        self._repo = repo_medicos

    def obtener_perfil(self, medico_id: MedicoId) -> Medico:
        medico = self._repo.obtener_por_id(medico_id)
        if medico is None:
            raise NoEncontradoError("El perfil profesional del médico aún no ha sido registrado.")
        return medico

    def guardar_perfil(self, medico_id: MedicoId, datos: DatosPerfilMedico) -> Medico:
        existente = self._repo.obtener_por_id(medico_id)
        if existente is None:
            medico = Medico(
                id=medico_id,
                nombres=datos.nombres,
                cedula=datos.cedula,
                registro_msp=datos.registro_msp,
                especialidad=datos.especialidad,
                centro_salud=datos.centro_salud,
                pausa_silencio_seg=datos.pausa_silencio_seg,
                onboarding_completo=datos.onboarding_completo,
            )
        else:
            existente.actualizar_perfil(
                nombres=datos.nombres,
                cedula=datos.cedula,
                registro_msp=datos.registro_msp,
                especialidad=datos.especialidad,
                centro_salud=datos.centro_salud,
                pausa_silencio_seg=datos.pausa_silencio_seg,
                onboarding_completo=datos.onboarding_completo,
            )
            medico = existente

        if self._repo.existe_cedula(medico.cedula, excluir_medico_id=medico_id):
            raise ConflictoError("Ya existe otro médico registrado con esa cédula.")
        if self._repo.existe_registro_msp(medico.registro_msp, excluir_medico_id=medico_id):
            raise ConflictoError("Ya existe otro médico registrado con ese registro MSP.")

        return self._repo.guardar(medico)


def _validar_correo(email: str) -> str:
    limpio = email.strip().lower()
    if "@" not in limpio or "." not in limpio.split("@")[-1]:
        raise ReglaNegocioError("El correo electrónico no tiene un formato válido.", codigo="email")
    return limpio


def _validar_password(password: str) -> None:
    if len(password) < 6:
        raise ReglaNegocioError(
            "La contraseña debe tener al menos 6 caracteres.",
            codigo="password_corta",
        )
