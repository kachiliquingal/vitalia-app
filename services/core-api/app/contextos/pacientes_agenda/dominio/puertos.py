"""Puertos de salida del contexto Pacientes y Agenda."""

from typing import Protocol
from uuid import UUID

from app.compartido.ids import MedicoId, PacienteId
from app.contextos.pacientes_agenda.dominio.antecedente import Antecedente
from app.contextos.pacientes_agenda.dominio.expediente import ConsultaExpediente
from app.contextos.pacientes_agenda.dominio.paciente import Paciente


class RepositorioPacientes(Protocol):
    """Puerto de persistencia para el agregado Paciente, aislado por medico_id."""

    def obtener_por_id(self, medico_id: MedicoId, paciente_id: PacienteId) -> Paciente | None:
        """Devuelve un paciente del médico autenticado o None si no existe."""
        ...

    def listar(self, medico_id: MedicoId, busqueda: str | None = None) -> list[Paciente]:
        """Lista pacientes del médico filtrando opcionalmente por nombre o cédula."""
        ...

    def existe_cedula(
        self,
        medico_id: MedicoId,
        cedula: str,
        excluir_paciente_id: PacienteId | None = None,
    ) -> bool:
        """Indica si el médico ya tiene otro paciente con la misma cédula."""
        ...

    def guardar(self, paciente: Paciente) -> Paciente:
        """Crea o actualiza un paciente y devuelve el estado persistido (con numero_hc)."""
        ...


class RepositorioAntecedentes(Protocol):
    """Puerto de persistencia para los antecedentes clínicos del paciente."""

    def listar_por_paciente(
        self,
        medico_id: MedicoId,
        paciente_id: PacienteId,
        solo_activos: bool = True,
    ) -> list[Antecedente]:
        """Lista los antecedentes del paciente pertenecientes al médico."""
        ...

    def crear(self, antecedente: Antecedente) -> Antecedente:
        """Persiste un nuevo antecedente del paciente."""
        ...

    def desactivar(
        self,
        medico_id: MedicoId,
        paciente_id: PacienteId,
        antecedente_id: UUID,
    ) -> bool:
        """Marca un antecedente como inactivo o lo elimina; devuelve False si no existe."""
        ...


class LectorHistorialConsultas(Protocol):
    """Puerto de lectura de consultas guardadas para armar el expediente clínico."""

    def listar_consultas_guardadas(
        self,
        medico_id: MedicoId,
        paciente_id: PacienteId,
    ) -> list[ConsultaExpediente]:
        """Devuelve las consultas guardadas del paciente ordenadas de más reciente a antigua."""
        ...
