from datetime import UTC, datetime

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.compartido.errores import ErrorAplicacion
from app.compartido.errores_http import registrar_manejadores_errores
from app.contextos.signos_vitales.dominio.errores import SensorNoDisponibleError
from app.contextos.signos_vitales.dominio.lectura import Lectura, Origen
from app.contextos.signos_vitales.dominio.puertos import SensorPort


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


def test_sensor_no_disponible_usa_el_formato_estandar_de_errores() -> None:
    api = FastAPI()
    registrar_manejadores_errores(api)

    @api.get("/lectura")
    def leer_sensor() -> dict[str, object]:
        tomar_lectura(SensorDePrueba(conectado=False))
        return {}

    respuesta = TestClient(api).get("/lectura")

    assert issubclass(SensorNoDisponibleError, ErrorAplicacion)
    assert respuesta.status_code == 503
    assert respuesta.json()["error"]["codigo"] == "sensor_no_disponible"
    assert respuesta.json()["error"]["mensaje"] == "El oxímetro está desconectado."
