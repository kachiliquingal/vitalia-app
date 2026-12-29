"""Agregado raíz Consulta con máquina de estados estricta y eventos de dominio."""

from datetime import datetime
from enum import StrEnum

from app.compartido.errores import ErrorAplicacion, ReglaNegocioError
from app.compartido.eventos import EventoDominio
from app.compartido.ids import ConsultaId, MedicoId, PacienteId, nuevo_uuid
from app.compartido.tiempo import validar_con_zona_horaria
from app.contextos.atencion_clinica.dominio.eventos import (
    ConsultaCancelada,
    ConsultaGuardada,
    ConsultaIniciada,
)


class EstadoConsulta(StrEnum):
    """Valores permitidos del enum public.consulta_estado."""

    PROGRAMADA = "programada"
    EN_CURSO = "en_curso"
    EN_DIALOGO = "en_dialogo"
    VALIDADA = "validada"
    GUARDADA = "guardada"
    CANCELADA = "cancelada"


class ModoConsulta(StrEnum):
    """Valores permitidos del enum public.modo_consulta."""

    MISMO_IDIOMA = "mismo_idioma"
    INTERPRETE = "interprete"


ESTADOS_ACTIVOS = frozenset(
    {
        EstadoConsulta.EN_CURSO,
        EstadoConsulta.EN_DIALOGO,
        EstadoConsulta.VALIDADA,
    }
)

TRANSICIONES_VALIDAS: dict[EstadoConsulta, frozenset[EstadoConsulta]] = {
    EstadoConsulta.PROGRAMADA: frozenset({EstadoConsulta.EN_CURSO, EstadoConsulta.CANCELADA}),
    EstadoConsulta.EN_CURSO: frozenset({EstadoConsulta.EN_DIALOGO, EstadoConsulta.CANCELADA}),
    EstadoConsulta.EN_DIALOGO: frozenset({EstadoConsulta.VALIDADA, EstadoConsulta.CANCELADA}),
    EstadoConsulta.VALIDADA: frozenset({EstadoConsulta.GUARDADA, EstadoConsulta.CANCELADA}),
    EstadoConsulta.GUARDADA: frozenset(),
    EstadoConsulta.CANCELADA: frozenset(),
}


class MedicoNoAutorizadoConsultaError(ErrorAplicacion):
    """Se lanza cuando otro médico intenta operar sobre una consulta ajena."""

    def __init__(self) -> None:
        super().__init__(
            mensaje="No tiene permisos para modificar esta consulta.",
            codigo="medico_no_autorizado",
            status_code=403,
        )


class Consulta:
    """Agregado raíz que gobierna el ciclo de vida de una atención médica."""

    def __init__(
        self,
        *,
        id: ConsultaId,
        medico_id: MedicoId,
        paciente_id: PacienteId,
        modo: ModoConsulta = ModoConsulta.MISMO_IDIOMA,
        programada_para: datetime | None = None,
        nota_clinica: str | None = None,
    ) -> None:
        if programada_para is not None:
            validar_con_zona_horaria(programada_para, "programada_para")

        self._id = id
        self._medico_id = medico_id
        self._paciente_id = paciente_id
        self._estado = EstadoConsulta.PROGRAMADA
        self._modo = ModoConsulta(modo)
        self._programada_para = programada_para
        self._iniciada_en: datetime | None = None
        self._guardada_en: datetime | None = None
        self._nota_clinica = nota_clinica.strip() if isinstance(nota_clinica, str) else None
        if self._nota_clinica == "":
            self._nota_clinica = None
        self._creado_en: datetime | None = None
        self._eventos: list[EventoDominio] = []

    @classmethod
    def crear_programada(
        cls,
        *,
        medico_id: MedicoId,
        paciente_id: PacienteId,
        programada_para: datetime,
        modo: ModoConsulta = ModoConsulta.MISMO_IDIOMA,
        nota_clinica: str | None = None,
    ) -> "Consulta":
        """Crea una consulta nueva en estado programada."""
        return cls(
            id=ConsultaId(nuevo_uuid()),
            medico_id=medico_id,
            paciente_id=paciente_id,
            modo=modo,
            programada_para=programada_para,
            nota_clinica=nota_clinica,
        )

    @classmethod
    def reconstruir(
        cls,
        *,
        id: ConsultaId,
        medico_id: MedicoId,
        paciente_id: PacienteId,
        estado: EstadoConsulta,
        modo: ModoConsulta,
        programada_para: datetime | None,
        iniciada_en: datetime | None,
        guardada_en: datetime | None,
        nota_clinica: str | None,
        creado_en: datetime | None = None,
    ) -> "Consulta":
        """Reconstruye una consulta desde BD sin disparar eventos ni validaciones de alta."""
        consulta = cls.__new__(cls)
        consulta._id = id
        consulta._medico_id = medico_id
        consulta._paciente_id = paciente_id
        consulta._estado = EstadoConsulta(estado)
        consulta._modo = ModoConsulta(modo)
        consulta._programada_para = programada_para
        consulta._iniciada_en = iniciada_en
        consulta._guardada_en = guardada_en
        consulta._nota_clinica = nota_clinica
        consulta._creado_en = creado_en
        consulta._eventos = []
        return consulta

    @property
    def id(self) -> ConsultaId:
        return self._id

    @property
    def medico_id(self) -> MedicoId:
        return self._medico_id

    @property
    def paciente_id(self) -> PacienteId:
        return self._paciente_id

    @property
    def estado(self) -> EstadoConsulta:
        return self._estado

    @property
    def modo(self) -> ModoConsulta:
        return self._modo

    @property
    def programada_para(self) -> datetime | None:
        return self._programada_para

    @property
    def iniciada_en(self) -> datetime | None:
        return self._iniciada_en

    @property
    def guardada_en(self) -> datetime | None:
        return self._guardada_en

    @property
    def nota_clinica(self) -> str | None:
        return self._nota_clinica

    @property
    def creado_en(self) -> datetime | None:
        return self._creado_en

    @property
    def esta_activa(self) -> bool:
        return self._estado in ESTADOS_ACTIVOS

    def _verificar_medico(self, medico_id: MedicoId) -> None:
        if medico_id != self._medico_id:
            raise MedicoNoAutorizadoConsultaError()

    def _transicionar(self, destino: EstadoConsulta) -> None:
        if destino not in TRANSICIONES_VALIDAS[self._estado]:
            raise ReglaNegocioError(
                f"No se puede pasar una consulta de '{self._estado.value}' a '{destino.value}'.",
                codigo="transicion_estado_invalida",
            )
        self._estado = destino

    def iniciar(
        self,
        *,
        medico_id: MedicoId,
        cuando: datetime,
        modo: ModoConsulta | None = None,
    ) -> None:
        """Pasa la consulta de programada a en_curso y registra ConsultaIniciada."""
        self._verificar_medico(medico_id)
        validar_con_zona_horaria(cuando, "iniciada_en")
        self._transicionar(EstadoConsulta.EN_CURSO)
        if modo is not None:
            self._modo = ModoConsulta(modo)
        self._iniciada_en = cuando
        self._eventos.append(
            ConsultaIniciada(
                consulta_id=self._id,
                medico_id=self._medico_id,
                paciente_id=self._paciente_id,
                iniciada_en=cuando,
            )
        )

    def pasar_a_dialogo(self, *, medico_id: MedicoId) -> None:
        """Pasa la consulta de en_curso a en_dialogo (Diálogo de Cierre)."""
        self._verificar_medico(medico_id)
        self._transicionar(EstadoConsulta.EN_DIALOGO)

    def marcar_validada(self, *, medico_id: MedicoId) -> None:
        """Pasa la consulta de en_dialogo a validada tras la Validación Médica."""
        self._verificar_medico(medico_id)
        self._transicionar(EstadoConsulta.VALIDADA)

    def marcar_guardada(self, *, medico_id: MedicoId, cuando: datetime) -> None:
        """Cierra definitivamente la consulta (validada -> guardada)."""
        self._verificar_medico(medico_id)
        validar_con_zona_horaria(cuando, "guardada_en")
        if self._iniciada_en is not None and cuando < self._iniciada_en:
            raise ReglaNegocioError(
                "La fecha de guardado no puede ser anterior al inicio de la consulta.",
                codigo="guardada_en_invalida",
            )
        self._transicionar(EstadoConsulta.GUARDADA)
        self._guardada_en = cuando
        self._eventos.append(
            ConsultaGuardada(
                consulta_id=self._id,
                medico_id=self._medico_id,
                paciente_id=self._paciente_id,
                guardada_en=cuando,
            )
        )

    def cancelar(self, *, medico_id: MedicoId) -> None:
        """Cancela una consulta que todavía no ha sido guardada."""
        self._verificar_medico(medico_id)
        self._transicionar(EstadoConsulta.CANCELADA)
        self._eventos.append(
            ConsultaCancelada(
                consulta_id=self._id,
                medico_id=self._medico_id,
                paciente_id=self._paciente_id,
            )
        )

    def extraer_eventos(self) -> tuple[EventoDominio, ...]:
        """Devuelve los eventos pendientes del agregado y limpia la lista interna."""
        pendientes = tuple(self._eventos)
        self._eventos = []
        return pendientes
