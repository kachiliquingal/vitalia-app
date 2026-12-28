"""Agregado RegistroSignosVitales: una lectura asociada a una consulta.

Al registrarse calcula sus alertas y anota LecturaRegistrada (siempre) y un
AlertaDeSignosEmitida por cada alerta. El médico
puede validarla una sola vez. Los eventos se acumulan en el agregado y la capa
de aplicación los publica con `extraer_eventos()` después de guardarlo.
"""

from datetime import datetime
from uuid import UUID

from app.compartido.eventos import EventoDominio
from app.compartido.ids import ConsultaId, MedicoId, nuevo_uuid
from app.contextos.signos_vitales.dominio.alertas import Alerta, evaluar_alertas
from app.contextos.signos_vitales.dominio.errores import (
    LecturaInvalidaError,
    SignosYaValidadosError,
)
from app.contextos.signos_vitales.dominio.eventos import (
    AlertaDeSignosEmitida,
    LecturaRegistrada,
    SignosVitalesValidados,
)
from app.contextos.signos_vitales.dominio.lectura import Lectura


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
        self.id = id
        self.consulta_id = consulta_id
        self.medico_id = medico_id
        self.lectura = lectura
        self.alertas = alertas
        self.validada_en = validada_en
        self._eventos: list[EventoDominio] = []

    @classmethod
    def registrar(
        cls,
        consulta_id: ConsultaId,
        medico_id: MedicoId,
        lectura: Lectura,
        id: UUID | None = None,
    ) -> "RegistroSignosVitales":
        """Crea el registro, evalúa sus alertas y anota sus eventos."""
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

    def validar(self, cuando: datetime) -> None:
        """El médico confirma la lectura. Solo se puede hacer una vez."""
        if self.esta_validado:
            raise SignosYaValidadosError()
        if cuando.tzinfo is None:
            raise LecturaInvalidaError(
                "La fecha de validación debe incluir zona horaria.", campo="validada_en"
            )
        self.validada_en = cuando
        self._eventos.append(
            SignosVitalesValidados(
                registro_id=self.id, consulta_id=self.consulta_id, validada_en=cuando
            )
        )

    def extraer_eventos(self) -> list[EventoDominio]:
        """Devuelve los eventos pendientes y los vacía, para publicarlos una sola vez."""
        eventos, self._eventos = self._eventos, []
        return eventos
