"""Casos de uso de Signos Vitales: ingesta, consulta y validación médica en lote."""

from dataclasses import dataclass
from datetime import UTC, datetime

from app.compartido.eventos import BusEventos
from app.compartido.ids import ConsultaId, MedicoId
from app.contextos.signos_vitales.dominio.errores import LecturaInvalidaError
from app.contextos.signos_vitales.dominio.lectura import Lectura, Origen, PresionArterial
from app.contextos.signos_vitales.dominio.puertos_persistencia import (
    RepositorioSignosVitales,
    ValidadorConsultaSignosPort,
)
from app.contextos.signos_vitales.dominio.registro import RegistroSignosVitales


@dataclass(frozen=True)
class DatosLecturaSignos:
    """Entrada desacoplada para registrar una lectura de signos vitales."""

    medida_en: datetime
    origen: Origen
    temperatura_c: float | None = None
    spo2_pct: int | None = None
    sistolica_mmhg: int | None = None
    diastolica_mmhg: int | None = None
    frecuencia_cardiaca_lpm: int | None = None
    peso_kg: float | None = None


@dataclass(frozen=True)
class ResultadoValidacionLote:
    """Resultado de la validación idempotente de lecturas pendientes."""

    validadas: int
    lecturas: list[RegistroSignosVitales]


class ServicioSignosVitales:
    """Orquesta el dominio de PF-40 con persistencia y bus de eventos."""

    def __init__(
        self,
        repo_signos: RepositorioSignosVitales,
        validador_consulta: ValidadorConsultaSignosPort,
        bus_eventos: BusEventos | None = None,
    ) -> None:
        self._repo = repo_signos
        self._validador = validador_consulta
        self._bus = bus_eventos or BusEventos()

    def registrar_lectura(
        self,
        *,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
        datos: DatosLecturaSignos,
    ) -> RegistroSignosVitales:
        """Valida dominio y alertas (PF-40), guarda la lectura y publica eventos."""
        self._validador.verificar_consulta_activa(medico_id, consulta_id)

        presion = _construir_presion(datos.sistolica_mmhg, datos.diastolica_mmhg)
        lectura = Lectura(
            medida_en=datos.medida_en,
            origen=datos.origen,
            temperatura_c=datos.temperatura_c,
            spo2_pct=datos.spo2_pct,
            presion=presion,
            frecuencia_cardiaca_lpm=datos.frecuencia_cardiaca_lpm,
            peso_kg=datos.peso_kg,
        )
        registro = RegistroSignosVitales.registrar(
            consulta_id=consulta_id,
            medico_id=medico_id,
            lectura=lectura,
        )
        guardado = self._repo.guardar(registro)
        for evento in registro.extraer_eventos():
            self._bus.publicar(evento)
        return guardado

    def listar_lecturas(
        self,
        *,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
        solo_pendientes: bool = False,
    ) -> list[RegistroSignosVitales]:
        """Lista lecturas de la consulta por medida_en ascendente (sin exigir activa)."""
        self._validador.verificar_pertenencia(medico_id, consulta_id)
        return self._repo.listar_por_consulta(
            medico_id,
            consulta_id,
            solo_pendientes=solo_pendientes,
        )

    def validar_lecturas_pendientes(
        self,
        *,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
        ahora: datetime | None = None,
    ) -> ResultadoValidacionLote:
        """Valida de forma idempotente todas las lecturas con validada_en IS NULL."""
        self._validador.verificar_consulta_activa(medico_id, consulta_id)
        momento = ahora or datetime.now(UTC)

        todas = self._repo.listar_por_consulta(medico_id, consulta_id, solo_pendientes=False)
        pendientes = [reg for reg in todas if not reg.esta_validado]

        for reg in pendientes:
            reg.validar(medico_id, momento)

        if pendientes:
            self._repo.actualizar_validaciones(pendientes)
            for reg in pendientes:
                for evento in reg.extraer_eventos():
                    self._bus.publicar(evento)

        return ResultadoValidacionLote(validadas=len(pendientes), lecturas=todas)


def _construir_presion(
    sistolica: int | None,
    diastolica: int | None,
) -> PresionArterial | None:
    if sistolica is None and diastolica is None:
        return None
    if sistolica is None or diastolica is None:
        campo = "sistolica_mmhg" if sistolica is None else "diastolica_mmhg"
        raise LecturaInvalidaError(
            "Si se envía presión arterial, deben incluirse sistólica y diastólica.",
            campo=campo,
        )
    return PresionArterial(sistolica_mmhg=sistolica, diastolica_mmhg=diastolica)
