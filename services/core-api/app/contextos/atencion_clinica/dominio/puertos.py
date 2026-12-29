"""Puertos de salida del contexto Atención Clínica."""

from dataclasses import dataclass
from datetime import datetime
from typing import Protocol

from app.compartido.ids import ConsultaId, MedicoId, PacienteId
from app.contextos.atencion_clinica.dominio.consulta import Consulta


@dataclass(frozen=True)
class DatosPacienteConsulta:
    """Vista mínima del paciente requerida para iniciar una consulta."""

    id: PacienteId
    medico_id: MedicoId
    nombres: str
    idioma: str
    consentimiento_audio: bool
    consentimiento_audio_en: datetime | None


@dataclass(frozen=True)
class EstadoDisponibilidadCuota:
    """Resultado de consultar la política de cuota diaria del médico."""

    puede_iniciar: bool
    se_reinicia_en: datetime


@dataclass(frozen=True)
class ElementoAgenda:
    """Entrada de la agenda diaria con datos básicos del paciente."""

    consulta_id: ConsultaId
    paciente_id: PacienteId
    paciente_nombres: str
    paciente_numero_hc: str
    paciente_idioma: str
    estado: str
    modo: str
    programada_para: datetime


class RepositorioConsultas(Protocol):
    """Puerto de persistencia del agregado Consulta, aislado por medico_id."""

    def obtener_por_id(self, medico_id: MedicoId, consulta_id: ConsultaId) -> Consulta | None:
        """Devuelve una consulta del médico autenticado o None."""
        ...

    def obtener_activa(self, medico_id: MedicoId) -> Consulta | None:
        """Devuelve la consulta activa (en_curso, en_dialogo o validada) si existe."""
        ...

    def listar_agenda(
        self,
        medico_id: MedicoId,
        inicio_dia: datetime,
        fin_dia: datetime,
    ) -> list[ElementoAgenda]:
        """Lista consultas programadas del médico en [inicio_dia, fin_dia) ordenadas."""
        ...

    def guardar(self, consulta: Consulta) -> Consulta:
        """Crea o actualiza la consulta en la base de datos."""
        ...


class LectorPacienteParaConsulta(Protocol):
    """Puerto proveedor/cliente para consultar idioma y consentimiento del paciente."""

    def obtener_datos_paciente(
        self,
        medico_id: MedicoId,
        paciente_id: PacienteId,
    ) -> DatosPacienteConsulta | None:
        """Devuelve datos básicos y consentimiento del paciente o None si no pertenece al médico."""
        ...


class VerificadorCuotaPort(Protocol):
    """Puerto de política conformista para consultar si el médico tiene cuota disponible."""

    def verificar_disponibilidad(
        self,
        medico_id: MedicoId,
        ahora: datetime,
    ) -> EstadoDisponibilidadCuota:
        """Indica si el médico puede iniciar una nueva consulta en este momento."""
        ...
