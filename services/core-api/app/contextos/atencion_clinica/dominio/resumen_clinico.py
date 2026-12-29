"""Entidad ResumenClinico: borrador IA en solo lectura y Validación Médica en 2 pasos."""

from collections.abc import Iterable, Mapping
from copy import deepcopy
from datetime import datetime
from enum import StrEnum
from types import MappingProxyType
from typing import Any

from app.compartido.errores import ErrorAplicacion, ReglaNegocioError
from app.compartido.eventos import EventoDominio
from app.compartido.ids import ConsultaId, MedicoId
from app.contextos.atencion_clinica.dominio.eventos_cierre import (
    AlergiasConfirmadas,
    BorradorDeResumenGenerado,
    ResumenValidado,
)
from app.contextos.atencion_clinica.dominio.receta import LineaReceta


class OrigenDiagnostico(StrEnum):
    """Valores permitidos del enum public.origen_diagnostico."""

    VOZ = "voz"
    MANUAL = "manual"


class IdiomaEntrega(StrEnum):
    """Valores permitidos del enum public.idioma_tipo para entrega hablada."""

    ESPANOL = "espanol"
    KICHWA = "kichwa"
    INGLES = "ingles"


class MedicoNoAutorizadoResumenError(ErrorAplicacion):
    """Se lanza cuando otro médico intenta operar sobre un resumen clínico ajeno."""

    def __init__(self) -> None:
        super().__init__(
            mensaje="No tiene permisos para modificar este resumen clínico.",
            codigo="medico_no_autorizado",
            status_code=403,
        )


def _validar_zona_horaria(valor: datetime, campo: str) -> datetime:
    if (
        not isinstance(valor, datetime)
        or valor.tzinfo is None
        or valor.tzinfo.utcoffset(valor) is None
    ):
        raise ReglaNegocioError(
            f"El campo '{campo}' debe incluir zona horaria.",
            codigo=f"{campo}_invalido",
        )
    return valor


def _limpiar_opcional(valor: str | None) -> str | None:
    if valor is None:
        return None
    limpio = valor.strip()
    return limpio or None


class ResumenClinico:
    """Registro clínico 1:1 con Consulta; garantiza borrador inmutable y 2 confirmaciones."""

    def __init__(
        self,
        *,
        consulta_id: ConsultaId,
        medico_id: MedicoId,
        borrador: Mapping[str, Any] | None = None,
        motivo_sintomas: str | None = None,
        diagnostico: str | None = None,
        diagnostico_cie10: str | None = None,
        diagnostico_origen: OrigenDiagnostico | None = None,
        indicaciones: str | None = None,
        idioma_entrega: IdiomaEntrega = IdiomaEntrega.ESPANOL,
        entrega_texto: str | None = None,
    ) -> None:
        self._consulta_id = consulta_id
        self._medico_id = medico_id
        self._borrador: dict[str, Any] | None = (
            deepcopy(dict(borrador)) if borrador is not None else None
        )
        self._motivo_sintomas = _limpiar_opcional(motivo_sintomas)
        self._diagnostico = _limpiar_opcional(diagnostico)
        cie10 = _limpiar_opcional(diagnostico_cie10)
        self._diagnostico_cie10 = cie10.upper() if cie10 else None
        self._diagnostico_origen = (
            OrigenDiagnostico(diagnostico_origen) if diagnostico_origen is not None else None
        )
        if (self._diagnostico or self._diagnostico_cie10) and self._diagnostico_origen is None:
            raise ReglaNegocioError(
                "Debe indicar el origen del diagnóstico ('voz' o 'manual').",
                codigo="diagnostico_origen_requerido",
            )
        self._indicaciones = _limpiar_opcional(indicaciones)
        self._idioma_entrega = IdiomaEntrega(idioma_entrega)
        self._entrega_texto = _limpiar_opcional(entrega_texto)
        self._resumen_confirmado_en: datetime | None = None
        self._alergias_confirmadas_en: datetime | None = None
        self._creado_en: datetime | None = None
        self._actualizado_en: datetime | None = None
        self._eventos: list[EventoDominio] = []

        if self._borrador is not None:
            self._eventos.append(
                BorradorDeResumenGenerado(
                    consulta_id=self._consulta_id,
                    medico_id=self._medico_id,
                )
            )

    @classmethod
    def reconstruir(
        cls,
        *,
        consulta_id: ConsultaId,
        medico_id: MedicoId,
        borrador: Mapping[str, Any] | None,
        motivo_sintomas: str | None,
        diagnostico: str | None,
        diagnostico_cie10: str | None,
        diagnostico_origen: OrigenDiagnostico | None,
        indicaciones: str | None,
        idioma_entrega: IdiomaEntrega,
        entrega_texto: str | None,
        resumen_confirmado_en: datetime | None,
        alergias_confirmadas_en: datetime | None,
        creado_en: datetime | None = None,
        actualizado_en: datetime | None = None,
    ) -> "ResumenClinico":
        """Reconstruye un ResumenClinico desde BD sin emitir eventos."""
        resumen = cls.__new__(cls)
        resumen._consulta_id = consulta_id
        resumen._medico_id = medico_id
        resumen._borrador = deepcopy(dict(borrador)) if borrador is not None else None
        resumen._motivo_sintomas = motivo_sintomas
        resumen._diagnostico = diagnostico
        resumen._diagnostico_cie10 = diagnostico_cie10
        resumen._diagnostico_origen = (
            OrigenDiagnostico(diagnostico_origen) if diagnostico_origen is not None else None
        )
        resumen._indicaciones = indicaciones
        resumen._idioma_entrega = IdiomaEntrega(idioma_entrega)
        resumen._entrega_texto = entrega_texto
        resumen._resumen_confirmado_en = resumen_confirmado_en
        resumen._alergias_confirmadas_en = alergias_confirmadas_en
        resumen._creado_en = creado_en
        resumen._actualizado_en = actualizado_en
        resumen._eventos = []
        return resumen

    @property
    def consulta_id(self) -> ConsultaId:
        return self._consulta_id

    @property
    def medico_id(self) -> MedicoId:
        return self._medico_id

    @property
    def borrador(self) -> Mapping[str, Any] | None:
        """Devuelve una vista de solo lectura del borrador original de la IA."""
        if self._borrador is None:
            return None
        return MappingProxyType(deepcopy(self._borrador))

    @property
    def motivo_sintomas(self) -> str | None:
        return self._motivo_sintomas

    @property
    def diagnostico(self) -> str | None:
        return self._diagnostico

    @property
    def diagnostico_cie10(self) -> str | None:
        return self._diagnostico_cie10

    @property
    def diagnostico_origen(self) -> OrigenDiagnostico | None:
        return self._diagnostico_origen

    @property
    def indicaciones(self) -> str | None:
        return self._indicaciones

    @property
    def idioma_entrega(self) -> IdiomaEntrega:
        return self._idioma_entrega

    @property
    def entrega_texto(self) -> str | None:
        return self._entrega_texto

    @property
    def resumen_confirmado_en(self) -> datetime | None:
        return self._resumen_confirmado_en

    @property
    def alergias_confirmadas_en(self) -> datetime | None:
        return self._alergias_confirmadas_en

    @property
    def creado_en(self) -> datetime | None:
        return self._creado_en

    @property
    def actualizado_en(self) -> datetime | None:
        return self._actualizado_en

    @property
    def validacion_medica_completa(self) -> bool:
        """True únicamente cuando ambos pasos de validación han sido confirmados."""
        return (
            self._resumen_confirmado_en is not None
            and self._alergias_confirmadas_en is not None
        )

    def _verificar_medico(self, medico_id: MedicoId) -> None:
        if medico_id != self._medico_id:
            raise MedicoNoAutorizadoResumenError()

    def editar_contenido(
        self,
        *,
        medico_id: MedicoId,
        motivo_sintomas: str | None = None,
        diagnostico: str | None = None,
        diagnostico_cie10: str | None = None,
        diagnostico_origen: OrigenDiagnostico | None = None,
        indicaciones: str | None = None,
        idioma_entrega: IdiomaEntrega | None = None,
    ) -> None:
        """Actualiza el resumen editado por el médico sin alterar el borrador de la IA."""
        self._verificar_medico(medico_id)
        nuevo_diag = _limpiar_opcional(diagnostico)
        nuevo_cie10 = _limpiar_opcional(diagnostico_cie10)
        nuevo_origen = (
            OrigenDiagnostico(diagnostico_origen) if diagnostico_origen is not None else None
        )
        if (nuevo_diag or nuevo_cie10) and nuevo_origen is None:
            raise ReglaNegocioError(
                "Debe indicar el origen del diagnóstico ('voz' o 'manual').",
                codigo="diagnostico_origen_requerido",
            )

        self._motivo_sintomas = _limpiar_opcional(motivo_sintomas)
        self._diagnostico = nuevo_diag
        self._diagnostico_cie10 = nuevo_cie10.upper() if nuevo_cie10 else None
        self._diagnostico_origen = nuevo_origen
        self._indicaciones = _limpiar_opcional(indicaciones)
        if idioma_entrega is not None:
            self._idioma_entrega = IdiomaEntrega(idioma_entrega)
        # Cualquier edición clínica obliga a volver a confirmar el paso 1.
        self._resumen_confirmado_en = None

    def confirmar_resumen(self, *, medico_id: MedicoId, cuando: datetime) -> None:
        """Paso 1 de la Validación Médica: confirma el contenido clínico y signos."""
        self._verificar_medico(medico_id)
        _validar_zona_horaria(cuando, "resumen_confirmado_en")
        if not self._motivo_sintomas and not self._diagnostico:
            raise ReglaNegocioError(
                "Debe registrar al menos el motivo/síntomas o diagnóstico antes de confirmar.",
                codigo="resumen_incompleto",
            )
        self._resumen_confirmado_en = cuando
        self._eventos.append(
            ResumenValidado(
                consulta_id=self._consulta_id,
                medico_id=self._medico_id,
                confirmado_en=cuando,
            )
        )

    def confirmar_alergias(
        self,
        *,
        medico_id: MedicoId,
        cuando: datetime,
        lineas_receta: Iterable[LineaReceta] = (),
    ) -> None:
        """Paso 2 de la Validación Médica: exige que no haya alertas de alergia sin aceptar."""
        self._verificar_medico(medico_id)
        _validar_zona_horaria(cuando, "alergias_confirmadas_en")
        _exigir_sin_alertas_pendientes(lineas_receta)
        self._alergias_confirmadas_en = cuando
        self._eventos.append(
            AlergiasConfirmadas(
                consulta_id=self._consulta_id,
                medico_id=self._medico_id,
                confirmadas_en=cuando,
            )
        )

    def registrar_entrega_hablada(
        self,
        *,
        medico_id: MedicoId,
        idioma_entrega: IdiomaEntrega,
        entrega_texto: str,
    ) -> None:
        """Guarda únicamente el texto traducido de indicaciones (nunca PDF ni audio)."""
        self._verificar_medico(medico_id)
        if not isinstance(entrega_texto, str) or not entrega_texto.strip():
            raise ReglaNegocioError(
                "El texto de entrega hablada no puede estar vacío.",
                codigo="entrega_texto_invalido",
            )
        self._idioma_entrega = IdiomaEntrega(idioma_entrega)
        self._entrega_texto = entrega_texto.strip()

    def verificar_listo_para_guardar(
        self,
        lineas_receta: Iterable[LineaReceta] = (),
    ) -> None:
        """Invariante final previa a guardar la consulta en una transacción."""
        if self._resumen_confirmado_en is None:
            raise ReglaNegocioError(
                "Debe confirmar el resumen clínico (paso 1) antes de guardar la consulta.",
                codigo="resumen_no_confirmado",
            )
        if self._alergias_confirmadas_en is None:
            raise ReglaNegocioError(
                "Debe confirmar la revisión de alergias (paso 2) antes de guardar la consulta.",
                codigo="alergias_no_confirmadas",
            )
        _exigir_sin_alertas_pendientes(lineas_receta)

    def extraer_eventos(self) -> tuple[EventoDominio, ...]:
        """Devuelve los eventos pendientes del resumen y limpia la cola interna."""
        pendientes = tuple(self._eventos)
        self._eventos = []
        return pendientes


def _exigir_sin_alertas_pendientes(lineas_receta: Iterable[LineaReceta]) -> None:
    pendientes = [
        linea.medicamento for linea in lineas_receta if linea.requiere_confirmacion_alergia
    ]
    if pendientes:
        raise ReglaNegocioError(
            "Existen medicamentos con alerta de alergia sin confirmación explícita del médico.",
            codigo="alerta_alergia_pendiente",
            detalle={"medicamentos": pendientes},
        )
