from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest

from app.compartido.eventos import BusEventos
from app.compartido.ids import ConsultaId, MedicoId
from app.contextos.signos_vitales.dominio.alertas import Severidad, TipoAlerta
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
from app.contextos.signos_vitales.dominio.lectura import Lectura, Origen, PresionArterial
from app.contextos.signos_vitales.dominio.registro import (
    TOLERANCIA_RELOJ,
    RegistroSignosVitales,
)

AHORA = datetime(2026, 12, 27, 15, 0, tzinfo=UTC)
CONSULTA = ConsultaId(uuid4())
MEDICO = MedicoId(uuid4())


def registrar(**valores: object) -> RegistroSignosVitales:
    lectura = Lectura(medida_en=AHORA, origen=Origen.SIMULADO, **valores)  # type: ignore[arg-type]
    return RegistroSignosVitales.registrar(CONSULTA, MEDICO, lectura)


def test_registro_normal_solo_avisa_que_hay_una_lectura_pendiente() -> None:
    registro = registrar(temperatura_c=36.7, spo2_pct=98, presion=PresionArterial(115, 75))

    assert not registro.tiene_alertas
    assert registro.codigos_alerta == []
    (evento,) = registro.extraer_eventos()
    assert isinstance(evento, LecturaRegistrada)
    assert evento.registro_id == registro.id
    assert evento.consulta_id == CONSULTA
    assert evento.medida_en == AHORA
    assert evento.tiene_alertas is False


def test_registro_con_fiebre_anota_la_lectura_y_su_alerta() -> None:
    registro = registrar(temperatura_c=38.4, spo2_pct=96)

    assert registro.codigos_alerta == ["fiebre"]
    lectura_registrada, evento = registro.extraer_eventos()
    assert isinstance(lectura_registrada, LecturaRegistrada)
    assert lectura_registrada.tiene_alertas is True
    assert isinstance(evento, AlertaDeSignosEmitida)
    assert evento.registro_id == registro.id
    assert evento.consulta_id == CONSULTA
    assert evento.alerta.tipo is TipoAlerta.FIEBRE
    assert evento.alerta.severidad is Severidad.MODERADA
    assert evento.medida_en == AHORA


def test_un_evento_por_cada_alerta_despues_de_lectura_registrada() -> None:
    registro = registrar(temperatura_c=39.4, spo2_pct=90, presion=PresionArterial(182, 112))

    primero, *alertas = registro.extraer_eventos()

    assert isinstance(primero, LecturaRegistrada)
    assert [e.alerta.tipo for e in alertas] == [  # type: ignore[attr-defined]
        TipoAlerta.FIEBRE,
        TipoAlerta.SPO2_BAJA,
        TipoAlerta.PRESION_ALTA,
    ]


def test_extraer_eventos_los_vacia_para_no_publicarlos_dos_veces() -> None:
    registro = registrar(spo2_pct=89)

    assert len(registro.extraer_eventos()) == 2
    assert registro.extraer_eventos() == []


def test_el_medico_valida_una_sola_vez() -> None:
    registro = registrar(temperatura_c=37.0)
    registro.extraer_eventos()  # descarta LecturaRegistrada
    validacion = AHORA + timedelta(minutes=3)

    registro.validar(MEDICO, validacion)

    assert registro.esta_validado
    assert registro.validada_en == validacion
    (evento,) = registro.extraer_eventos()
    assert isinstance(evento, SignosVitalesValidados)
    with pytest.raises(SignosYaValidadosError):
        registro.validar(MEDICO, validacion + timedelta(minutes=1))


def test_la_validacion_exige_zona_horaria() -> None:
    registro = registrar(temperatura_c=37.0)

    with pytest.raises(LecturaInvalidaError):
        registro.validar(MEDICO, datetime(2026, 12, 27, 15, 3))

    assert not registro.esta_validado


def test_los_eventos_se_pueden_publicar_en_el_bus_compartido() -> None:
    bus = BusEventos()
    recibidas: list[str] = []
    bus.suscribir(
        AlertaDeSignosEmitida,
        lambda e: recibidas.append(e.alerta.mensaje),  # type: ignore[attr-defined]
    )

    for evento in registrar(temperatura_c=38.4).extraer_eventos():
        bus.publicar(evento)

    assert recibidas == ["Fiebre: 38.4 °C"]


def test_solo_el_medico_de_la_consulta_puede_validar() -> None:
    registro = registrar(temperatura_c=37.0)

    with pytest.raises(MedicoNoAutorizadoError) as error:
        registro.validar(MedicoId(uuid4()), AHORA + timedelta(minutes=3))

    assert error.value.status_code == 403
    assert error.value.codigo == "medico_no_autorizado"
    assert not registro.esta_validado


def test_la_validacion_no_puede_ser_anterior_a_la_medicion() -> None:
    registro = registrar(temperatura_c=37.0)

    with pytest.raises(LecturaInvalidaError, match="anterior a la medición"):
        registro.validar(MEDICO, AHORA - TOLERANCIA_RELOJ - timedelta(seconds=1))

    assert not registro.esta_validado


def test_una_lectura_adelantada_dentro_de_la_tolerancia_se_puede_validar() -> None:
    """El equipo marcó la lectura 2 min por delante del servidor: no bloquea la validación."""
    registro = registrar(temperatura_c=37.0)
    cuando = AHORA - timedelta(minutes=2)

    registro.validar(MEDICO, cuando)

    assert registro.validada_en == cuando


def test_se_puede_validar_justo_en_el_limite_de_la_tolerancia() -> None:
    registro = registrar(temperatura_c=37.0)

    registro.validar(MEDICO, AHORA - TOLERANCIA_RELOJ)

    assert registro.esta_validado


def test_se_puede_validar_en_el_mismo_instante_de_la_medicion() -> None:
    registro = registrar(temperatura_c=37.0)

    registro.validar(MEDICO, AHORA)

    assert registro.validada_en == AHORA


@pytest.mark.parametrize(
    "atributo", ["id", "consulta_id", "medico_id", "lectura", "alertas", "validada_en"]
)
def test_el_estado_del_registro_es_de_solo_lectura(atributo: str) -> None:
    registro = registrar(temperatura_c=38.4)

    with pytest.raises(AttributeError):
        setattr(registro, atributo, None)


def lectura_en(medida_en: datetime) -> Lectura:
    return Lectura(medida_en=medida_en, origen=Origen.MANUAL, spo2_pct=97)


def test_rechaza_una_lectura_con_fecha_futura() -> None:
    lectura = lectura_en(AHORA + timedelta(hours=1))

    with pytest.raises(LecturaInvalidaError) as error:
        RegistroSignosVitales.registrar(CONSULTA, MEDICO, lectura, ahora=AHORA)

    assert error.value.detalle == {"campo": "medida_en"}


def test_acepta_diferencias_de_reloj_dentro_de_la_tolerancia() -> None:
    lectura = lectura_en(AHORA + timedelta(minutes=5))

    registro = RegistroSignosVitales.registrar(CONSULTA, MEDICO, lectura, ahora=AHORA)

    assert registro.lectura.medida_en == AHORA + timedelta(minutes=5)


def test_rechaza_lo_que_pasa_la_tolerancia_por_un_segundo() -> None:
    lectura = lectura_en(AHORA + timedelta(minutes=5, seconds=1))

    with pytest.raises(LecturaInvalidaError):
        RegistroSignosVitales.registrar(CONSULTA, MEDICO, lectura, ahora=AHORA)


def test_sin_hora_de_referencia_usa_la_hora_actual() -> None:
    futura = lectura_en(datetime.now(UTC) + timedelta(days=365))

    with pytest.raises(LecturaInvalidaError):
        RegistroSignosVitales.registrar(CONSULTA, MEDICO, futura)


def test_la_hora_de_referencia_exige_zona_horaria() -> None:
    with pytest.raises(LecturaInvalidaError) as error:
        RegistroSignosVitales.registrar(
            CONSULTA, MEDICO, lectura_en(AHORA), ahora=datetime(2026, 12, 27, 15, 0)
        )

    assert error.value.detalle == {"campo": "ahora"}
