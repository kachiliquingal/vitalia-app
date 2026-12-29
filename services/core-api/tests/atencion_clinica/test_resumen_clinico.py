"""Pruebas unitarias de ResumenClinico: borrador inmutable y Validación Médica en 2 pasos."""

from datetime import UTC, datetime
from uuid import uuid4

import pytest

from app.compartido.errores import ReglaNegocioError
from app.compartido.ids import ConsultaId, MedicoId
from app.contextos.atencion_clinica.dominio.eventos_cierre import (
    AlergiasConfirmadas,
    BorradorDeResumenGenerado,
    ResumenValidado,
)
from app.contextos.atencion_clinica.dominio.receta import LineaReceta
from app.contextos.atencion_clinica.dominio.resumen_clinico import (
    IdiomaEntrega,
    MedicoNoAutorizadoResumenError,
    OrigenDiagnostico,
    ResumenClinico,
)


def test_borrador_es_de_solo_lectura_y_emite_evento_al_crearse() -> None:
    medico_id = MedicoId(uuid4())
    consulta_id = ConsultaId(uuid4())
    resumen = ResumenClinico(
        consulta_id=consulta_id,
        medico_id=medico_id,
        borrador={"motivo": "Dolor de garganta", "sugerencia_ia": "Faringitis"},
    )

    eventos = resumen.extraer_eventos()
    assert len(eventos) == 1
    assert isinstance(eventos[0], BorradorDeResumenGenerado)

    vista = resumen.borrador
    assert vista is not None
    with pytest.raises(TypeError):
        vista["motivo"] = "Editado"  # type: ignore[index]


def test_validacion_en_dos_pasos_bloquea_guardado_si_falta_confirmacion_o_alerta() -> None:
    medico_id = MedicoId(uuid4())
    consulta_id = ConsultaId(uuid4())
    ahora = datetime.now(UTC)

    resumen = ResumenClinico(
        consulta_id=consulta_id,
        medico_id=medico_id,
        borrador={"motivo": "Odinofagia"},
    )
    resumen.extraer_eventos()

    with pytest.raises(ReglaNegocioError) as exc_origen:
        resumen.editar_contenido(
            medico_id=medico_id,
            motivo_sintomas="Dolor de garganta y fiebre",
            diagnostico="Faringitis aguda",
            diagnostico_cie10="j02.9",
            diagnostico_origen=None,
        )
    assert exc_origen.value.codigo == "diagnostico_origen_requerido"

    resumen.editar_contenido(
        medico_id=medico_id,
        motivo_sintomas="Dolor de garganta y fiebre",
        diagnostico="Faringitis aguda",
        diagnostico_cie10="j02.9",
        diagnostico_origen=OrigenDiagnostico.VOZ,
        indicaciones="Líquidos tibios y reposo",
    )
    assert resumen.diagnostico_cie10 == "J02.9"

    with pytest.raises(ReglaNegocioError) as exc_paso1:
        resumen.verificar_listo_para_guardar()
    assert exc_paso1.value.codigo == "resumen_no_confirmado"

    resumen.confirmar_resumen(medico_id=medico_id, cuando=ahora)
    assert isinstance(resumen.extraer_eventos()[0], ResumenValidado)

    with pytest.raises(ReglaNegocioError) as exc_paso2:
        resumen.verificar_listo_para_guardar()
    assert exc_paso2.value.codigo == "alergias_no_confirmadas"

    linea_alerta = LineaReceta.crear(
        consulta_id=consulta_id,
        medico_id=medico_id,
        medicamento="Amoxicilina",
        frecuencia="Cada 8 horas",
        duracion="7 días",
        alergias_activas=["Penicilina"],
    )

    with pytest.raises(ReglaNegocioError) as exc_alergia:
        resumen.confirmar_alergias(
            medico_id=medico_id,
            cuando=ahora,
            lineas_receta=[linea_alerta],
        )
    assert exc_alergia.value.codigo == "alerta_alergia_pendiente"

    linea_alerta.aceptar_alerta_alergia(medico_id)
    resumen.confirmar_alergias(
        medico_id=medico_id,
        cuando=ahora,
        lineas_receta=[linea_alerta],
    )
    assert isinstance(resumen.extraer_eventos()[0], AlergiasConfirmadas)
    assert resumen.validacion_medica_completa is True

    resumen.verificar_listo_para_guardar(lineas_receta=[linea_alerta])


def test_editar_despues_de_confirmar_invalida_paso1_y_bloquea_otro_medico() -> None:
    medico_id = MedicoId(uuid4())
    otro_medico = MedicoId(uuid4())
    ahora = datetime.now(UTC)

    resumen = ResumenClinico(
        consulta_id=ConsultaId(uuid4()),
        medico_id=medico_id,
        motivo_sintomas="Cefalea",
    )
    resumen.confirmar_resumen(medico_id=medico_id, cuando=ahora)
    assert resumen.resumen_confirmado_en == ahora

    with pytest.raises(MedicoNoAutorizadoResumenError) as exc_auth:
        resumen.registrar_entrega_hablada(
            medico_id=otro_medico,
            idioma_entrega=IdiomaEntrega.KICHWA,
            entrega_texto="Hampita upyanki",
        )
    assert exc_auth.value.status_code == 403

    resumen.editar_contenido(
        medico_id=medico_id,
        motivo_sintomas="Cefalea tensional",
        diagnostico="Cefalea",
        diagnostico_origen=OrigenDiagnostico.MANUAL,
    )
    assert resumen.resumen_confirmado_en is None

    resumen.registrar_entrega_hablada(
        medico_id=medico_id,
        idioma_entrega=IdiomaEntrega.KICHWA,
        entrega_texto="Paracetamol hampita 8 pachamanta upyanki.",
    )
    assert resumen.idioma_entrega == IdiomaEntrega.KICHWA
    assert resumen.entrega_texto == "Paracetamol hampita 8 pachamanta upyanki."
