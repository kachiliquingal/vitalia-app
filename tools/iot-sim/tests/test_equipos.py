from iot_sim.equipos import Equipo, TipoEquipo, crear_equipos


def test_crea_los_tres_equipos_del_figma_llenos_y_conectados() -> None:
    equipos = crear_equipos()

    assert set(equipos) == {TipoEquipo.TERMOMETRO, TipoEquipo.OXIMETRO, TipoEquipo.TENSIOMETRO}
    for equipo in equipos.values():
        assert equipo.bateria_pct == 100.0
        assert equipo.conectado is True


def test_la_bateria_baja_y_nunca_queda_negativa() -> None:
    equipo = Equipo("sim-oximetro-01", TipoEquipo.OXIMETRO, "Oxímetro", bateria_pct=1.0)

    equipo.gastar_bateria(0.4)
    assert equipo.bateria_pct == 0.6

    equipo.gastar_bateria(5)
    assert equipo.bateria_pct == 0.0


def test_a_dict_redondea_la_bateria() -> None:
    equipo = Equipo("sim-termometro-01", TipoEquipo.TERMOMETRO, "Termómetro", bateria_pct=87.6)

    assert equipo.a_dict() == {
        "id": "sim-termometro-01",
        "tipo": "termometro",
        "nombre": "Termómetro",
        "bateria_pct": 88,
        "conectado": True,
    }
