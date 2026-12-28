"""Pruebas unitarias del agregado Consulta, máquina de estados y eventos."""

from datetime import datetime, timedelta
from uuid import uuid4

import pytest

from app.compartido.errores import ReglaNegocioError
from app.compartido.eventos import BusEventos
from app.compartido.ids import MedicoId, PacienteId
from app.compartido.tiempo import ZONA_ECUADOR
from app.contextos.atencion_clinica.dominio.consulta import (
    Consulta,
    EstadoConsulta,
    MedicoNoAutorizadoConsultaError,
    ModoConsulta,
)
from app.contextos.atencion_clinica.dominio.eventos import (
    ConsultaCancelada,
    ConsultaGuardada,
    ConsultaIniciada,
)


def _nueva_consulta() -> tuple[Consulta, MedicoId]:
    medico_id = MedicoId(uuid4())
    inicio = datetime(2026, 12, 28, 9, 0, tzinfo=ZONA_ECUADOR)
    consulta = Consulta.crear_programada(
        medico_id=medico_id,
        paciente_id=PacienteId(uuid4()),
        programada_para=inicio,
        modo=ModoConsulta.INTERPRETE,
    )
    return consulta, medico_id


def test_flujo_completo_de_estados_emite_eventos_y_publica_en_bus() -> None:
    consulta, medico_id = _nueva_consulta()
    t0 = datetime(2026, 12, 28, 9, 5, tzinfo=ZONA_ECUADOR)
    t1 = t0 + timedelta(minutes=15)

    bus = BusEventos()
    recibidos: list[object] = []
    bus.suscribir(ConsultaIniciada, recibidos.append)
    bus.suscribir(ConsultaGuardada, recibidos.append)

    consulta.iniciar(medico_id=medico_id, cuando=t0)
    assert consulta.estado == EstadoConsulta.EN_CURSO
    assert consulta.esta_activa is True
    for ev in consulta.extraer_eventos():
        bus.publicar(ev)

    consulta.pasar_a_dialogo(medico_id=medico_id)
    assert consulta.estado == EstadoConsulta.EN_DIALOGO

    consulta.marcar_validada(medico_id=medico_id)
    assert consulta.estado == EstadoConsulta.VALIDADA

    consulta.marcar_guardada(medico_id=medico_id, cuando=t1)
    assert consulta.estado == EstadoConsulta.GUARDADA
    assert consulta.esta_activa is False
    for ev in consulta.extraer_eventos():
        bus.publicar(ev)

    assert len(recibidos) == 2
    assert isinstance(recibidos[0], ConsultaIniciada)
    assert isinstance(recibidos[1], ConsultaGuardada)


def test_rechaza_saltos_de_estado_invalidos() -> None:
    consulta, medico_id = _nueva_consulta()
    t0 = datetime(2026, 12, 28, 9, 5, tzinfo=ZONA_ECUADOR)

    with pytest.raises(ReglaNegocioError) as exc_info:
        consulta.pasar_a_dialogo(medico_id=medico_id)
    assert exc_info.value.codigo == "transicion_estado_invalida"

    consulta.iniciar(medico_id=medico_id, cuando=t0)
    with pytest.raises(ReglaNegocioError) as exc_info:
        consulta.marcar_guardada(medico_id=medico_id, cuando=t0)
    assert exc_info.value.codigo == "transicion_estado_invalida"


def test_impide_guardar_antes_de_iniciar_y_bloquea_otro_medico() -> None:
    consulta, medico_id = _nueva_consulta()
    otro_medico = MedicoId(uuid4())
    t0 = datetime(2026, 12, 28, 9, 30, tzinfo=ZONA_ECUADOR)

    with pytest.raises(MedicoNoAutorizadoConsultaError) as exc_auth:
        consulta.iniciar(medico_id=otro_medico, cuando=t0)
    assert exc_auth.value.status_code == 403

    consulta.iniciar(medico_id=medico_id, cuando=t0)
    consulta.pasar_a_dialogo(medico_id=medico_id)
    consulta.marcar_validada(medico_id=medico_id)

    with pytest.raises(ReglaNegocioError) as exc_fecha:
        consulta.marcar_guardada(medico_id=medico_id, cuando=t0 - timedelta(minutes=1))
    assert exc_fecha.value.codigo == "guardada_en_invalida"


def test_cancelar_emite_evento_y_no_permite_reactivar() -> None:
    consulta, medico_id = _nueva_consulta()
    consulta.cancelar(medico_id=medico_id)
    assert consulta.estado == EstadoConsulta.CANCELADA
    eventos = consulta.extraer_eventos()
    assert len(eventos) == 1
    assert isinstance(eventos[0], ConsultaCancelada)

    with pytest.raises(ReglaNegocioError):
        consulta.iniciar(
            medico_id=medico_id,
            cuando=datetime(2026, 12, 28, 10, 0, tzinfo=ZONA_ECUADOR),
        )
