import pytest

from iot_sim.cliente_core_api import (
    ClienteCoreApi,
    CoreApiNoDisponible,
    CredencialesInvalidas,
    LecturaRechazada,
    SinConsultaActiva,
)
from iot_sim.escenarios import Escenario
from iot_sim.generador import GeneradorLecturas
from tests.servidor_falso import CONSULTA, EMAIL, PASSWORD, CoreApiFalso, crear_cliente_http


def cliente_para(servidor: CoreApiFalso, password: str = PASSWORD) -> ClienteCoreApi:
    return ClienteCoreApi(
        "http://core-api.test", EMAIL, password, cliente=crear_cliente_http(servidor)
    )


def lectura_fiebre() -> dict[str, object]:
    return GeneradorLecturas(Escenario.FIEBRE, semilla=1).siguiente().a_dict()


def test_inicia_sesion_busca_la_consulta_activa_y_envia_la_lectura() -> None:
    servidor = CoreApiFalso()
    cliente = cliente_para(servidor)

    guardada = cliente.enviar_lectura(lectura_fiebre())

    assert servidor.rutas == [
        "POST /auth/login",
        "GET /consultas/activa",
        f"POST /consultas/{CONSULTA}/signos",
    ]
    assert cliente.consulta_id == CONSULTA
    assert guardada["alertas"][0]["codigo"] == "fiebre"
    assert servidor.lecturas[0]["origen"] == "simulado"


def test_reutiliza_el_token_y_la_consulta_en_los_siguientes_envios() -> None:
    servidor = CoreApiFalso()
    cliente = cliente_para(servidor)

    cliente.enviar_lectura(lectura_fiebre())
    cliente.enviar_lectura(lectura_fiebre())

    assert servidor.logins == 1
    assert servidor.rutas.count("GET /consultas/activa") == 1
    assert len(servidor.lecturas) == 2


def test_si_el_token_vence_inicia_sesion_otra_vez_y_reintenta() -> None:
    servidor = CoreApiFalso()
    cliente = cliente_para(servidor)
    cliente.enviar_lectura(lectura_fiebre())

    servidor.vencer_tokens()
    cliente.enviar_lectura(lectura_fiebre())

    assert servidor.logins == 2
    assert len(servidor.lecturas) == 2


def test_credenciales_incorrectas_no_se_reintentan() -> None:
    servidor = CoreApiFalso()

    with pytest.raises(CredencialesInvalidas):
        cliente_para(servidor, password="incorrecta").enviar_lectura(lectura_fiebre())

    assert servidor.lecturas == []


def test_sin_consulta_activa_avisa_para_esperar() -> None:
    servidor = CoreApiFalso(consulta_activa=None)

    with pytest.raises(SinConsultaActiva):
        cliente_para(servidor).enviar_lectura(lectura_fiebre())


@pytest.mark.parametrize("estado", [404, 409])
def test_si_la_consulta_termino_busca_la_nueva_consulta_activa(estado: int) -> None:
    servidor = CoreApiFalso()
    cliente = cliente_para(servidor)
    cliente.enviar_lectura(lectura_fiebre())

    servidor.consulta_activa = "c0ffee00-0000-4000-8000-000000000001"
    servidor.respuestas_post = [estado]
    cliente.enviar_lectura(lectura_fiebre())

    assert cliente.consulta_id == servidor.consulta_activa
    assert servidor.rutas[-1] == f"POST /consultas/{servidor.consulta_activa}/signos"


def test_si_ya_no_hay_consulta_activa_tras_el_cierre_avisa() -> None:
    servidor = CoreApiFalso()
    cliente = cliente_para(servidor)
    cliente.enviar_lectura(lectura_fiebre())

    servidor.respuestas_post = [409]
    servidor.consulta_activa = None
    with pytest.raises(SinConsultaActiva):
        cliente.enviar_lectura(lectura_fiebre())
    assert cliente.consulta_id is None


def test_una_lectura_rechazada_se_informa_sin_detener_el_cliente() -> None:
    servidor = CoreApiFalso(respuestas_post=[422])
    cliente = cliente_para(servidor)

    with pytest.raises(LecturaRechazada, match="lectura_invalida"):
        cliente.enviar_lectura(lectura_fiebre())
    assert cliente.enviar_lectura(lectura_fiebre())["alertas"]


def test_core_api_caido_o_con_error_del_servidor() -> None:
    servidor = CoreApiFalso(caido=True)
    with pytest.raises(CoreApiNoDisponible):
        cliente_para(servidor).enviar_lectura(lectura_fiebre())

    servidor = CoreApiFalso(respuestas_post=[500])
    with pytest.raises(CoreApiNoDisponible):
        cliente_para(servidor).enviar_lectura(lectura_fiebre())
