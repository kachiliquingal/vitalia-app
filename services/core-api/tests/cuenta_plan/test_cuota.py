"""Pruebas unitarias de CuotaDiaria: 10 base, premio +1, bloqueo y planes de pago."""

from datetime import date
from uuid import uuid4

import pytest

from app.compartido.errores import ReglaNegocioError
from app.compartido.ids import MedicoId
from app.contextos.cuenta_plan.dominio.cuota import CuotaDiaria
from app.contextos.cuenta_plan.dominio.eventos import CuotaAgotada, PremioOtorgado
from app.contextos.cuenta_plan.dominio.medico import PlanTipo


def test_plan_esencial_otorga_premio_en_la_decima_y_bloquea_en_la_onceava() -> None:
    cuota = CuotaDiaria(
        medico_id=MedicoId(uuid4()),
        fecha=date(2026, 12, 28),
        plan=PlanTipo.ESENCIAL,
        consultas_completadas=9,
        premio_otorgado=False,
    )
    assert cuota.limite_diario == 10
    assert cuota.consultas_restantes == 1
    assert cuota.bloqueada is False

    cuota.registrar_consulta_guardada()
    assert cuota.consultas_completadas == 10
    assert cuota.premio_otorgado is True
    assert cuota.limite_diario == 11
    assert cuota.consultas_restantes == 1
    assert cuota.bloqueada is False
    eventos_10 = cuota.extraer_eventos()
    assert len(eventos_10) == 1
    assert isinstance(eventos_10[0], PremioOtorgado)

    cuota.registrar_consulta_guardada()
    assert cuota.consultas_completadas == 11
    assert cuota.consultas_restantes == 0
    assert cuota.bloqueada is True
    assert cuota.puede_iniciar_consulta is False
    eventos_11 = cuota.extraer_eventos()
    assert len(eventos_11) == 1
    assert isinstance(eventos_11[0], CuotaAgotada)
    assert cuota.se_reinicia_en.hour == 0
    assert cuota.se_reinicia_en.day == 29


@pytest.mark.parametrize("plan", [PlanTipo.ILIMITADO, PlanTipo.PRO])
def test_planes_de_pago_no_tienen_limite_ni_bloqueo(plan: PlanTipo) -> None:
    cuota = CuotaDiaria(
        medico_id=MedicoId(uuid4()),
        fecha=date(2026, 12, 28),
        plan=plan,
        consultas_completadas=25,
    )
    cuota.registrar_consulta_guardada()
    assert cuota.consultas_completadas == 26
    assert cuota.limite_diario is None
    assert cuota.consultas_restantes is None
    assert cuota.bloqueada is False
    assert cuota.extraer_eventos() == ()


@pytest.mark.parametrize("valor_malo", [-1, True, False])
def test_cuota_rechaza_contadores_invalidos(valor_malo: int) -> None:
    with pytest.raises(ReglaNegocioError) as exc_info:
        CuotaDiaria(
            medico_id=MedicoId(uuid4()),
            fecha=date(2026, 12, 28),
            plan=PlanTipo.ESENCIAL,
            consultas_completadas=valor_malo,
        )
    assert exc_info.value.codigo == "cuota_invalida"
