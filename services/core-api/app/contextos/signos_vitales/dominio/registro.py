"""Agregado RegistroSignosVitales: una lectura asociada a una consulta.

Al registrarse rechaza las lecturas con fecha futura (más allá de una tolerancia
de reloj), calcula sus alertas y anota LecturaRegistrada (siempre) y un
AlertaDeSignosEmitida por cada alerta. Solo el médico de la consulta puede
validarla, una sola vez y no antes de la medición. El estado se expone como
propiedades de solo lectura: solo cambia a través de los métodos del agregado.
Los eventos se acumulan y la capa de aplicación los publica con
`extraer_eventos()` después de guardarlo.
"""

from datetime import UTC, datetime, timedelta
from uuid import UUID

from app.compartido.eventos import EventoDominio
from app.compartido.ids import ConsultaId, MedicoId, nuevo_uuid
from app.contextos.signos_vitales.dominio.alertas import Alerta, evaluar_alertas
from app.contextos.signos_vitales.dominio.errores import (
    LecturaInvalidaError,
    MedicoNoAutorizadoError,
    SignosYaValidadosError,
)
from app.contextos.signos_vitales.dominio.eventos import (
    AlertaDeSignosEmitida,
    LecturaRegistrada,
    SignosVitalesValidados,
)
from app.contextos.signos_vitales.dominio.lectura import Lectura

# Margen para diferencias de reloj entre el equipo que mide y el servidor.
TOLERANCIA_RELOJ = timedelta(minutes=5)


class RegistroSignosVitales:
    def __init__(
        self,
        id: UUID,
        consulta_id: ConsultaId,
        medico_id: MedicoId,
        lectura: Lectura,
        alertas: tuple[Alerta, ...],
        validada_en: datetime | None = None,
    ) -> None:
        self._id = id
        self._consulta_id = consulta_id
        self._medico_id = medico_id
        self._lectura = lectura
        self._alertas = tuple(alertas)
        self._validada_en = validada_en
        self._eventos: list[EventoDominio] = []

    @property
    def id(self) -> UUID:
        return self._id

    @property
    def consulta_id(self) -> ConsultaId:
        return self._consulta_id

    @property
    def medico_id(self) -> MedicoId:
        return self._medico_id

    @property
    def lectura(self) -> Lectura:
        return self._lectura

    @property
    def alertas(self) -> tuple[Alerta, ...]:
        return self._alertas

    @property
    def validada_en(self) -> datetime | None:
        return self._validada_en

    @classmethod
    def registrar(
        cls,
        consulta_id: ConsultaId,
        medico_id: MedicoId,
        lectura: Lectura,
        id: UUID | None = None,
        ahora: datetime | None = None,
    ) -> "RegistroSignosVitales":
        """Crea el registro, evalúa sus alertas y anota sus eventos.

        Rechaza la lectura si `medida_en` está en el futuro respecto de `ahora`
        (por defecto, la hora actual) más `TOLERANCIA_RELOJ`. Sin esta regla, una
        lectura mal fechada impediría validar después las lecturas de la consulta.
        """
        momento = ahora or datetime.now(UTC)
        if momento.tzinfo is None:
            raise LecturaInvalidaError(
                "La hora de referencia debe incluir zona horaria.", campo="ahora"
            )
        if lectura.medida_en > momento + TOLERANCIA_RELOJ:
            raise LecturaInvalidaError(
                "La fecha y hora de la lectura no puede estar en el futuro.",
                campo="medida_en",
            )
        registro = cls(
            id=id or nuevo_uuid(),
            consulta_id=consulta_id,
            medico_id=medico_id,
            lectura=lectura,
            alertas=evaluar_alertas(lectura),
        )
        registro._eventos.append(
            LecturaRegistrada(
                registro_id=registro.id,
                consulta_id=consulta_id,
                medida_en=lectura.medida_en,
                tiene_alertas=bool(registro.alertas),
            )
        )
        for alerta in registro.alertas:
            registro._eventos.append(
                AlertaDeSignosEmitida(
                    registro_id=registro.id,
                    consulta_id=consulta_id,
                    alerta=alerta,
                    medida_en=lectura.medida_en,
                )
            )
        return registro

    @property
    def tiene_alertas(self) -> bool:
        return bool(self.alertas)

    @property
    def esta_validado(self) -> bool:
        return self.validada_en is not None

    @property
    def codigos_alerta(self) -> list[str]:
        """Valores para la columna `alertas` (text[]) de la base de datos."""
        return [alerta.tipo.value for alerta in self.alertas]

    def validar(self, medico_id: MedicoId, cuando: datetime) -> None:
        """El médico de la consulta confirma la lectura, una sola vez."""
        if medico_id != self._medico_id:
            raise MedicoNoAutorizadoError()
        if self.esta_validado:
            raise SignosYaValidadosError()
        if cuando.tzinfo is None:
            raise LecturaInvalidaError(
                "La fecha de validación debe incluir zona horaria.", campo="validada_en"
            )
        # Misma tolerancia que al registrar: una lectura aceptada con el reloj del equipo
        # algo adelantado no debe bloquear la validación hasta que la hora la alcance.
        if cuando + TOLERANCIA_RELOJ < self._lectura.medida_en:
            raise LecturaInvalidaError(
                "La validación no puede ser anterior a la medición.", campo="validada_en"
            )
        self._validada_en = cuando
        self._eventos.append(
            SignosVitalesValidados(
                registro_id=self.id, consulta_id=self.consulta_id, validada_en=cuando
            )
        )

    def extraer_eventos(self) -> list[EventoDominio]:
        """Devuelve los eventos pendientes y los vacía, para publicarlos una sola vez."""
        eventos, self._eventos = self._eventos, []
        return eventos
