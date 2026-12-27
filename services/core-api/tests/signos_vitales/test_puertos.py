from datetime import UTC, datetime

import pytest

from app.contextos.signos_vitales.dominio.lectura import Lectura, Origen
from app.contextos.signos_vitales.dominio.puertos import SensorNoDisponibleError, SensorPort


class SensorDePrueba:
    """Adaptador falso: así se conectará el simulador IoT en la semana 2."""

    def __init__(self, conectado: bool = True) -> None:
        self.conectado = conectado

    def leer(self) -> Lectura:
        if not self.conectado:
            raise SensorNoDisponibleError("El oxímetro está desconectado.")
        return Lectura(
            medida_en=datetime(2026, 12, 27, 15, 0, tzinfo=UTC),
            origen=Origen.SIMULADO,
            spo2_pct=97,
        )


class SinLeer:
    pass


def tomar_lectura(sensor: SensorPort) -> Lectura:
    return sensor.leer()


def test_un_adaptador_con_leer_cumple_el_puerto() -> None:
    assert isinstance(SensorDePrueba(), SensorPort)
    assert not isinstance(SinLeer(), SensorPort)


def test_el_dominio_lee_del_puerto_sin_saber_de_donde_viene() -> None:
    lectura = tomar_lectura(SensorDePrueba())

    assert lectura.spo2_pct == 97
    assert lectura.origen is Origen.SIMULADO


def test_un_sensor_desconectado_avisa_con_su_error() -> None:
    with pytest.raises(SensorNoDisponibleError):
        tomar_lectura(SensorDePrueba(conectado=False))
