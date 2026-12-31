"""Casos de uso del cierre clínico: resumen, validación en 2 pasos, receta y guardado atómico."""

from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from app.compartido.errores import ErrorAplicacion, NoEncontradoError, ReglaNegocioError
from app.compartido.eventos import BusEventos
from app.compartido.ids import ConsultaId, MedicoId
from app.contextos.atencion_clinica.dominio.consulta import Consulta, EstadoConsulta
from app.contextos.atencion_clinica.dominio.puertos import RepositorioConsultas
from app.contextos.atencion_clinica.dominio.puertos_cierre import (
    ClienteIACierrePort,
    LectorAlergiasPacientePort,
    LectorIdentificadoresPacientePort,
    PurgadorAudioConsultaPort,
    RepositorioReceta,
    RepositorioResumenes,
    ResultadoGuardadoAtomico,
    UnidadGuardadoConsultaPort,
)
from app.contextos.atencion_clinica.dominio.receta import LineaReceta
from app.contextos.atencion_clinica.dominio.resumen_clinico import (
    IdiomaEntrega,
    OrigenDiagnostico,
    ResumenClinico,
)

ESTADOS_EDITABLES_CIERRE = frozenset(
    {
        EstadoConsulta.EN_CURSO,
        EstadoConsulta.EN_DIALOGO,
        EstadoConsulta.VALIDADA,
    }
)


@dataclass(frozen=True)
class DatosEditarResumen:
    """Campos editables del resumen clínico (el borrador IA es de solo lectura)."""

    motivo_sintomas: str | None = None
    diagnostico: str | None = None
    diagnostico_cie10: str | None = None
    diagnostico_origen: OrigenDiagnostico | None = None
    indicaciones: str | None = None
    idioma_entrega: IdiomaEntrega | None = None


@dataclass(frozen=True)
class DatosCrearRecetaItem:
    """Entrada para agregar una línea de medicamento contrastada contra alergias."""

    medicamento: str
    frecuencia: str
    duracion: str
    concentracion: str | None = None
    via: str | None = None
    indicacion: str | None = None


class ServicioCierreClinico:
    """Orquesta BCK-15, BCK-17, BCK-18 y BCK-19 respetando las reglas de dominio."""

    def __init__(
        self,
        repo_consultas: RepositorioConsultas,
        repo_resumenes: RepositorioResumenes,
        repo_receta: RepositorioReceta,
        lector_alergias: LectorAlergiasPacientePort,
        cliente_ia: ClienteIACierrePort,
        purgador_audio: PurgadorAudioConsultaPort,
        unidad_guardado: UnidadGuardadoConsultaPort,
        bus_eventos: BusEventos | None = None,
        lector_identificadores: LectorIdentificadoresPacientePort | None = None,
    ) -> None:
        self._consultas = repo_consultas
        self._resumenes = repo_resumenes
        self._receta = repo_receta
        self._alergias = lector_alergias
        self._ia = cliente_ia
        self._purgador = purgador_audio
        self._guardado = unidad_guardado
        self._bus = bus_eventos or BusEventos()
        self._lector_identificadores = lector_identificadores

    def _exigir_consulta(self, medico_id: MedicoId, consulta_id: ConsultaId) -> Consulta:
        consulta = self._consultas.obtener_por_id(medico_id, consulta_id)
        if consulta is None:
            raise NoEncontradoError("Consulta no encontrada.")
        return consulta

    def _exigir_resumen(self, medico_id: MedicoId, consulta_id: ConsultaId) -> ResumenClinico:
        self._exigir_consulta(medico_id, consulta_id)
        resumen = self._resumenes.obtener_por_consulta(medico_id, consulta_id)
        if resumen is None:
            raise NoEncontradoError("Resumen clínico no encontrado para esta consulta.")
        return resumen

    def _exigir_consulta_editable(
        self,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
    ) -> Consulta:
        consulta = self._exigir_consulta(medico_id, consulta_id)
        if consulta.estado not in ESTADOS_EDITABLES_CIERRE:
            raise ErrorAplicacion(
                mensaje=(
                    "No se puede modificar el registro clínico cuando la consulta está en "
                    f"estado '{consulta.estado.value}'."
                ),
                codigo="consulta_no_activa",
                status_code=409,
            )
        return consulta

    def _exigir_resumen_editable(
        self,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
    ) -> ResumenClinico:
        self._exigir_consulta_editable(medico_id, consulta_id)
        resumen = self._resumenes.obtener_por_consulta(medico_id, consulta_id)
        if resumen is None:
            raise NoEncontradoError("Resumen clínico no encontrado para esta consulta.")
        return resumen

    def obtener_resumen(self, medico_id: MedicoId, consulta_id: ConsultaId) -> ResumenClinico:
        return self._exigir_resumen(medico_id, consulta_id)

    def generar_borrador(
        self,
        *,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
        payload_ia: dict[str, Any],
    ) -> ResumenClinico:
        """Invoca services/ai (/resumen), guarda borrador solo lectura y purga audio en Redis."""
        consulta = self._exigir_consulta_editable(medico_id, consulta_id)
        payload = dict(payload_ia)
        if (
            payload.get("identificadores_paciente") is None
            and self._lector_identificadores is not None
        ):
            identificadores = self._lector_identificadores.obtener_identificadores(
                medico_id,
                consulta.paciente_id,
            )
            if identificadores is not None:
                payload["identificadores_paciente"] = identificadores

        borrador = self._ia.generar_borrador(payload)
        self._purgador.purgar_audio_consulta(consulta_id)

        idioma_raw = str(borrador.get("idioma_entrega") or IdiomaEntrega.ESPANOL.value)
        idioma = (
            IdiomaEntrega(idioma_raw)
            if idioma_raw in {i.value for i in IdiomaEntrega}
            else IdiomaEntrega.ESPANOL
        )
        motivo = borrador.get("motivo_sintomas")
        indicaciones = borrador.get("indicaciones")

        resumen = ResumenClinico(
            consulta_id=consulta_id,
            medico_id=medico_id,
            borrador=borrador,
            motivo_sintomas=motivo if isinstance(motivo, str) else None,
            indicaciones=indicaciones if isinstance(indicaciones, str) else None,
            idioma_entrega=idioma,
        )
        guardado = self._resumenes.guardar(resumen)
        for evento in resumen.extraer_eventos():
            self._bus.publicar(evento)
        return guardado

    def editar_resumen(
        self,
        *,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
        datos: DatosEditarResumen,
    ) -> ResumenClinico:
        """Crea o edita el resumen clínico conservando el borrador IA intacto."""
        self._exigir_consulta_editable(medico_id, consulta_id)
        resumen = self._resumenes.obtener_por_consulta(medico_id, consulta_id)
        if resumen is None:
            resumen = ResumenClinico(
                consulta_id=consulta_id,
                medico_id=medico_id,
                motivo_sintomas=datos.motivo_sintomas,
                diagnostico=datos.diagnostico,
                diagnostico_cie10=datos.diagnostico_cie10,
                diagnostico_origen=datos.diagnostico_origen,
                indicaciones=datos.indicaciones,
                idioma_entrega=datos.idioma_entrega or IdiomaEntrega.ESPANOL,
            )
        else:
            resumen.editar_contenido(
                medico_id=medico_id,
                motivo_sintomas=datos.motivo_sintomas,
                diagnostico=datos.diagnostico,
                diagnostico_cie10=datos.diagnostico_cie10,
                diagnostico_origen=datos.diagnostico_origen,
                indicaciones=datos.indicaciones,
                idioma_entrega=datos.idioma_entrega,
            )
        return self._resumenes.guardar(resumen)

    def confirmar_resumen(
        self,
        *,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
        ahora: datetime | None = None,
    ) -> ResumenClinico:
        """Paso 1 de Validación Médica: confirma el contenido clínico."""
        resumen = self._exigir_resumen_editable(medico_id, consulta_id)
        resumen.confirmar_resumen(medico_id=medico_id, cuando=ahora or datetime.now(UTC))
        guardado = self._resumenes.guardar(resumen)
        for evento in resumen.extraer_eventos():
            self._bus.publicar(evento)
        return guardado

    def confirmar_alergias(
        self,
        *,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
        ahora: datetime | None = None,
    ) -> ResumenClinico:
        """Paso 2 de Validación Médica: exige que toda alerta de alergia esté aceptada."""
        resumen = self._exigir_resumen_editable(medico_id, consulta_id)
        lineas = self._receta.listar_por_consulta(medico_id, consulta_id)
        resumen.confirmar_alergias(
            medico_id=medico_id,
            cuando=ahora or datetime.now(UTC),
            lineas_receta=lineas,
        )
        guardado = self._resumenes.guardar(resumen)
        for evento in resumen.extraer_eventos():
            self._bus.publicar(evento)
        return guardado

    def listar_receta(self, medico_id: MedicoId, consulta_id: ConsultaId) -> list[LineaReceta]:
        self._exigir_consulta(medico_id, consulta_id)
        return self._receta.listar_por_consulta(medico_id, consulta_id)

    def agregar_linea_receta(
        self,
        *,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
        datos: DatosCrearRecetaItem,
    ) -> LineaReceta:
        """Registra una línea de receta contrastándola con las alergias activas del paciente."""
        consulta = self._exigir_consulta_editable(medico_id, consulta_id)
        alergias = self._alergias.listar_alergias_activas(medico_id, consulta.paciente_id)
        linea = LineaReceta.crear(
            consulta_id=consulta_id,
            medico_id=medico_id,
            medicamento=datos.medicamento,
            frecuencia=datos.frecuencia,
            duracion=datos.duracion,
            concentracion=datos.concentracion,
            via=datos.via,
            indicacion=datos.indicacion,
            alergias_activas=alergias,
        )
        return self._receta.guardar(linea)

    def aceptar_alerta_receta(
        self,
        *,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
        item_id: UUID,
    ) -> LineaReceta:
        self._exigir_consulta_editable(medico_id, consulta_id)
        linea = self._receta.obtener_por_id(medico_id, consulta_id, item_id)
        if linea is None:
            raise NoEncontradoError("Línea de receta no encontrada.")
        linea.aceptar_alerta_alergia(medico_id)
        return self._receta.guardar(linea)

    def eliminar_linea_receta(
        self,
        *,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
        item_id: UUID,
    ) -> None:
        self._exigir_consulta_editable(medico_id, consulta_id)
        eliminada = self._receta.eliminar(medico_id, consulta_id, item_id)
        if not eliminada:
            raise NoEncontradoError("Línea de receta no encontrada.")

    def preparar_entrega_hablada(
        self,
        *,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
        idioma_entrega: IdiomaEntrega,
    ) -> ResumenClinico:
        """Arma indicaciones + receta y traduce al idioma_entrega si es distinto a español."""
        resumen = self._exigir_resumen_editable(medico_id, consulta_id)
        lineas = self._receta.listar_por_consulta(medico_id, consulta_id)
        texto_base = _construir_texto_entrega(resumen.indicaciones, lineas)
        if not texto_base:
            raise ReglaNegocioError(
                "Debe registrar indicaciones o al menos un medicamento para generar la entrega.",
                codigo="entrega_sin_contenido",
            )

        if idioma_entrega == IdiomaEntrega.ESPANOL:
            texto_final = texto_base
        else:
            consulta = self._exigir_consulta(medico_id, consulta_id)
            identificadores = (
                self._lector_identificadores.obtener_identificadores(
                    medico_id,
                    consulta.paciente_id,
                )
                if self._lector_identificadores is not None
                else None
            )
            if identificadores is not None:
                texto_final = self._ia.traducir_entrega(
                    texto=texto_base,
                    idioma_origen=IdiomaEntrega.ESPANOL.value,
                    idioma_destino=idioma_entrega.value,
                    identificadores_paciente=identificadores,
                )
            else:
                texto_final = self._ia.traducir_entrega(
                    texto=texto_base,
                    idioma_origen=IdiomaEntrega.ESPANOL.value,
                    idioma_destino=idioma_entrega.value,
                )

        resumen.registrar_entrega_hablada(
            medico_id=medico_id,
            idioma_entrega=idioma_entrega,
            entrega_texto=texto_final,
        )
        return self._resumenes.guardar(resumen)

    def guardar_consulta_transaccional(
        self,
        *,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
        ahora: datetime | None = None,
    ) -> ResultadoGuardadoAtomico:
        """Valida los 2 pasos y alertas, guarda en 1 transacción y purga audio temporal."""
        resumen = self._exigir_resumen(medico_id, consulta_id)
        lineas = self._receta.listar_por_consulta(medico_id, consulta_id)
        resumen.verificar_listo_para_guardar(lineas)

        resultado = self._guardado.guardar_en_transaccion(
            medico_id=medico_id,
            consulta_id=consulta_id,
            resumen=resumen,
            cuando=ahora or datetime.now(UTC),
        )
        audio_purgado = self._purgador.purgar_audio_consulta(consulta_id)
        return ResultadoGuardadoAtomico(
            consulta_id=resultado.consulta_id,
            guardada_en=resultado.guardada_en,
            signos_validados=resultado.signos_validados,
            consultas_completadas_hoy=resultado.consultas_completadas_hoy,
            premio_otorgado=resultado.premio_otorgado,
            audio_purgado=audio_purgado,
        )


def _construir_texto_entrega(indicaciones: str | None, lineas: list[LineaReceta]) -> str:
    partes: list[str] = []
    if indicaciones:
        partes.append(f"Indicaciones: {indicaciones}.")
    for linea in lineas:
        detalle = linea.medicamento
        if linea.concentracion:
            detalle += f" {linea.concentracion}"
        if linea.via:
            detalle += f" ({linea.via})"
        detalle += f": {linea.frecuencia} durante {linea.duracion}"
        if linea.indicacion:
            detalle += f". {linea.indicacion}"
        partes.append(detalle.rstrip(".") + ".")
    return " ".join(partes).strip()
