from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest

from app.compartido.eventos import BusEventos
from app.compartido.ids import ConsultaId, MedicoId
from app.contextos.signos_vitales.dominio.alertas import Severidad, TipoAlerta
from app.contextos.signos_vitales.dominio.errores import (
    LecturaInvalidaError,
    SignosYaValidadosError,
)
from app.contextos.signos_vitales.dominio.eventos import (
    AlertaSignoVitalDetectada,
    SignosVitalesValidados,
)
from app.contextos.signos_vitales.dominio.lectura import Lectura, Origen, PresionArterial
from app.contextos.signos_vitales.dominio.registro import RegistroSignosVitales

AHORA = datetime(2026, 12, 27, 15, 0, tzinfo=UTC)
CONSULTA = ConsultaId(uuid4())
MEDICO = MedicoId(uuid4())


def registrar(**valores: object) -> RegistroSignosVitales:
    lectura = Lectura(medida_en=AHORA, origen=Origen.SIMULADO, **valores)  # type: ignore[arg-type]
    return RegistroSignosVitales.registrar(CONSULTA, MEDICO, lectura)


def test_registro_normal_no_tiene_alertas_ni_eventos() -> None:
    registro = registrar(temperatura_c=36.7, spo2_pct=98, presion=PresionArterial(115, 75))

    assert not registro.tiene_alertas
    assert registro.codigos_alerta == []
    assert registro.extraer_eventos() == []


def test_registro_con_fiebre_anota_un_evento_de_alerta() -> None:
    registro = registrar(temperatura_c=38.4, spo2_pct=96)

    assert registro.codigos_alerta == ["fiebre"]
    (evento,) = registro.extraer_eventos()
    assert isinstance(evento, AlertaSignoVitalDetectada)
    assert evento.registro_id == registro.id
    assert evento.consulta_id == CONSULTA
    assert evento.alerta.tipo is TipoAlerta.FIEBRE
    assert evento.alerta.severidad is Severidad.MODERADA
    assert evento.medida_en == AHORA


def test_un_evento_por_cada_alerta() -> None:
    registro = registrar(temperatura_c=39.4, spo2_pct=90, presion=PresionArterial(182, 112))

    eventos = registro.extraer_eventos()

    assert [e.alerta.tipo for e in eventos] == [  # type: ignore[attr-defined]
        TipoAlerta.FIEBRE,
        TipoAlerta.SPO2_BAJA,
        TipoAlerta.PRESION_ALTA,
    ]


def test_extraer_eventos_los_vacia_para_no_publicarlos_dos_veces() -> None:
    registro = registrar(spo2_pct=89)

    assert len(registro.extraer_eventos()) == 1
    assert registro.extraer_eventos() == []


def test_el_medico_valida_una_sola_vez() -> None:
    registro = registrar(temperatura_c=37.0)
    validacion = AHORA + timedelta(minutes=3)

    registro.validar(validacion)

    assert registro.esta_validado
    assert registro.validada_en == validacion
    (evento,) = registro.extraer_eventos()
    assert isinstance(evento, SignosVitalesValidados)
    with pytest.raises(SignosYaValidadosError):
        registro.validar(validacion + timedelta(minutes=1))


def test_la_validacion_exige_zona_horaria() -> None:
    registro = registrar(temperatura_c=37.0)

    with pytest.raises(LecturaInvalidaError):
        registro.validar(datetime(2026, 12, 27, 15, 3))

    assert not registro.esta_validado


def test_los_eventos_se_pueden_publicar_en_el_bus_compartido() -> None:
    bus = BusEventos()
    recibidas: list[str] = []
    bus.suscribir(
        AlertaSignoVitalDetectada,
        lambda e: recibidas.append(e.alerta.mensaje),  # type: ignore[attr-defined]
    )

    for evento in registrar(temperatura_c=38.4).extraer_eventos():
        bus.publicar(evento)

    assert recibidas == ["Fiebre: 38.4 °C"]
