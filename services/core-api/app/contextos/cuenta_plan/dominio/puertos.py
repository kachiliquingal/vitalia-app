"""Puertos de salida del contexto Cuenta y Plan."""

from dataclasses import dataclass
from datetime import date
from typing import Protocol

from app.compartido.ids import MedicoId
from app.contextos.cuenta_plan.dominio.cuota import CuotaDiaria
from app.contextos.cuenta_plan.dominio.medico import Medico


@dataclass(frozen=True)
class SesionAuth:
    """Resultado de registro o inicio de sesión devuelto por el proveedor Auth."""

    medico_id: MedicoId
    email: str
    access_token: str | None
    refresh_token: str | None
    expires_in: int | None


class ProveedorAuthPort(Protocol):
    """Puerto para operaciones de identidad delegadas a Supabase Auth."""

    def registrar(self, email: str, password: str) -> SesionAuth:
        """Crea una cuenta nueva y devuelve su identificador y tokens si aplica."""
        ...

    def iniciar_sesion(self, email: str, password: str) -> SesionAuth:
        """Autentica con correo y contraseña y devuelve el JWT de sesión."""
        ...

    def recuperar_contrasena(self, email: str) -> None:
        """Solicita el envío del correo de recuperación de contraseña."""
        ...


class RepositorioMedicos(Protocol):
    """Puerto de persistencia para el agregado Medico."""

    def obtener_por_id(self, medico_id: MedicoId) -> Medico | None:
        """Obtiene el perfil del médico autenticado o None si aún no existe."""
        ...

    def existe_cedula(self, cedula: str, excluir_medico_id: MedicoId | None = None) -> bool:
        """Indica si otra cuenta ya tiene registrada la misma cédula."""
        ...

    def existe_registro_msp(
        self,
        registro_msp: str,
        excluir_medico_id: MedicoId | None = None,
    ) -> bool:
        """Indica si otra cuenta ya tiene registrado el mismo código MSP."""
        ...

    def guardar(self, medico: Medico) -> Medico:
        """Crea o actualiza el perfil del médico en el almacenamiento."""
        ...


class RepositorioCuotas(Protocol):
    """Puerto de persistencia para el control de cuota diaria del médico."""

    def obtener_o_inicializar(self, medico_id: MedicoId, fecha: date) -> CuotaDiaria:
        """Devuelve la cuota del día junto al plan del médico (crea fila en 0 si no existe)."""
        ...

    def guardar(self, cuota: CuotaDiaria) -> CuotaDiaria:
        """Persiste los cambios de consultas_completadas y premio_otorgado."""
        ...
