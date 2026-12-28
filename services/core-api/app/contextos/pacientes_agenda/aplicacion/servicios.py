"""Casos de uso del contexto Pacientes y Agenda."""

from dataclasses import dataclass
from datetime import UTC, date, datetime
from uuid import UUID

from app.compartido.errores import ConflictoError, NoEncontradoError
from app.compartido.ids import MedicoId, PacienteId, nuevo_uuid
from app.contextos.pacientes_agenda.dominio.antecedente import (
    Antecedente,
    SeveridadAntecedente,
    TipoAntecedente,
)
from app.contextos.pacientes_agenda.dominio.expediente import ExpedientePaciente
from app.contextos.pacientes_agenda.dominio.paciente import IdiomaTipo, Paciente, SexoTipo
from app.contextos.pacientes_agenda.dominio.puertos import (
    LectorHistorialConsultas,
    RepositorioAntecedentes,
    RepositorioPacientes,
)


@dataclass(frozen=True)
class DatosCrearPaciente:
    """Datos de entrada para dar de alta un nuevo paciente."""

    nombres: str
    cedula: str
    fecha_nacimiento: date
    sexo: SexoTipo
    idioma: IdiomaTipo = IdiomaTipo.ESPANOL
    telefono_emergencia: str | None = None
    grupo_sanguineo: str | None = None
    peso_kg: float | None = None
    talla_m: float | None = None
    consentimiento_audio: bool = False
    consentimiento_audio_en: datetime | None = None


@dataclass(frozen=True)
class DatosActualizarPaciente:
    """Datos editables del paciente."""

    nombres: str
    cedula: str
    fecha_nacimiento: date
    sexo: SexoTipo
    idioma: IdiomaTipo = IdiomaTipo.ESPANOL
    telefono_emergencia: str | None = None
    grupo_sanguineo: str | None = None
    peso_kg: float | None = None
    talla_m: float | None = None


@dataclass(frozen=True)
class DatosCrearAntecedente:
    """Datos de entrada para registrar un antecedente clínico."""

    tipo: TipoAntecedente
    descripcion: str
    severidad: SeveridadAntecedente | None = None


class ServicioPacientes:
    """Orquesta CRUD de pacientes, antecedentes y consulta de expediente clínico."""

    def __init__(
        self,
        repo_pacientes: RepositorioPacientes,
        repo_antecedentes: RepositorioAntecedentes,
        lector_historial: LectorHistorialConsultas,
    ) -> None:
        self._pacientes = repo_pacientes
        self._antecedentes = repo_antecedentes
        self._historial = lector_historial

    def crear_paciente(self, medico_id: MedicoId, datos: DatosCrearPaciente) -> Paciente:
        fecha_consentimiento = datos.consentimiento_audio_en
        if datos.consentimiento_audio is True and fecha_consentimiento is None:
            fecha_consentimiento = datetime.now(UTC)

        paciente = Paciente(
            id=PacienteId(nuevo_uuid()),
            medico_id=medico_id,
            nombres=datos.nombres,
            cedula=datos.cedula,
            fecha_nacimiento=datos.fecha_nacimiento,
            sexo=datos.sexo,
            idioma=datos.idioma,
            telefono_emergencia=datos.telefono_emergencia,
            grupo_sanguineo=datos.grupo_sanguineo,
            peso_kg=datos.peso_kg,
            talla_m=datos.talla_m,
            consentimiento_audio=datos.consentimiento_audio,
            consentimiento_audio_en=fecha_consentimiento,
        )

        if self._pacientes.existe_cedula(medico_id, paciente.cedula):
            raise ConflictoError(
                "Ya existe un paciente registrado con esa cédula para este médico."
            )

        return self._pacientes.guardar(paciente)

    def listar_pacientes(
        self,
        medico_id: MedicoId,
        busqueda: str | None = None,
    ) -> list[Paciente]:
        return self._pacientes.listar(medico_id, busqueda=busqueda)

    def obtener_paciente(self, medico_id: MedicoId, paciente_id: PacienteId) -> Paciente:
        paciente = self._pacientes.obtener_por_id(medico_id, paciente_id)
        if paciente is None:
            raise NoEncontradoError("Paciente no encontrado.")
        return paciente

    def actualizar_paciente(
        self,
        medico_id: MedicoId,
        paciente_id: PacienteId,
        datos: DatosActualizarPaciente,
    ) -> Paciente:
        paciente = self.obtener_paciente(medico_id, paciente_id)
        paciente.actualizar_datos(
            nombres=datos.nombres,
            cedula=datos.cedula,
            fecha_nacimiento=datos.fecha_nacimiento,
            sexo=datos.sexo,
            idioma=datos.idioma,
            telefono_emergencia=datos.telefono_emergencia,
            grupo_sanguineo=datos.grupo_sanguineo,
            peso_kg=datos.peso_kg,
            talla_m=datos.talla_m,
        )

        if self._pacientes.existe_cedula(
            medico_id,
            paciente.cedula,
            excluir_paciente_id=paciente_id,
        ):
            raise ConflictoError(
                "Ya existe otro paciente registrado con esa cédula para este médico."
            )

        return self._pacientes.guardar(paciente)

    def listar_antecedentes(
        self,
        medico_id: MedicoId,
        paciente_id: PacienteId,
        solo_activos: bool = True,
    ) -> list[Antecedente]:
        self.obtener_paciente(medico_id, paciente_id)
        return self._antecedentes.listar_por_paciente(
            medico_id, paciente_id, solo_activos=solo_activos
        )

    def agregar_antecedente(
        self,
        medico_id: MedicoId,
        paciente_id: PacienteId,
        datos: DatosCrearAntecedente,
    ) -> Antecedente:
        self.obtener_paciente(medico_id, paciente_id)
        antecedente = Antecedente(
            id=nuevo_uuid(),
            paciente_id=paciente_id,
            medico_id=medico_id,
            tipo=datos.tipo,
            descripcion=datos.descripcion,
            severidad=datos.severidad,
        )
        return self._antecedentes.crear(antecedente)

    def desactivar_antecedente(
        self,
        medico_id: MedicoId,
        paciente_id: PacienteId,
        antecedente_id: UUID,
    ) -> None:
        self.obtener_paciente(medico_id, paciente_id)
        desactivado = self._antecedentes.desactivar(medico_id, paciente_id, antecedente_id)
        if not desactivado:
            raise NoEncontradoError("Antecedente no encontrado.")

    def obtener_expediente(
        self,
        medico_id: MedicoId,
        paciente_id: PacienteId,
    ) -> ExpedientePaciente:
        paciente = self.obtener_paciente(medico_id, paciente_id)
        antecedentes = self._antecedentes.listar_por_paciente(
            medico_id, paciente_id, solo_activos=True
        )
        consultas = self._historial.listar_consultas_guardadas(medico_id, paciente_id)
        return ExpedientePaciente(
            paciente=paciente,
            antecedentes=tuple(antecedentes),
            consultas=tuple(consultas),
        )
