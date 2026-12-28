"""Pruebas unitarias de la entidad Medico y sus reglas de dominio."""

from uuid import uuid4

import pytest

from app.compartido.errores import ReglaNegocioError
from app.compartido.ids import MedicoId
from app.contextos.cuenta_plan.dominio.medico import Medico, PlanTipo


def _crear_medico(pausa_silencio_seg: int = 3) -> Medico:
    return Medico(
        id=MedicoId(uuid4()),
        nombres="Dra. María Elena Quishpe",
        cedula="1710034065",
        registro_msp="msp-2026-001",
        especialidad="Medicina Familiar",
        centro_salud="Centro de Salud Cayambe",
        pausa_silencio_seg=pausa_silencio_seg,
    )


@pytest.mark.parametrize("pausa", [2, 3, 5])
def test_acepta_pausas_de_silencio_permitidas(pausa: int) -> None:
    medico = _crear_medico(pausa_silencio_seg=pausa)
    assert medico.pausa_silencio_seg == pausa
    assert medico.registro_msp == "MSP-2026-001"
    assert medico.plan == PlanTipo.ESENCIAL


@pytest.mark.parametrize("pausa_invalida", [0, 1, 4, 6, -3, True, False])
def test_rechaza_pausas_de_silencio_invalidas(pausa_invalida: int) -> None:
    with pytest.raises(ReglaNegocioError) as exc_info:
        _crear_medico(pausa_silencio_seg=pausa_invalida)
    assert exc_info.value.codigo == "pausa_silencio_invalida"


def test_rechaza_registro_msp_invalido() -> None:
    with pytest.raises(ReglaNegocioError) as exc_info:
        Medico(
            id=MedicoId(uuid4()),
            nombres="Dra. María",
            cedula="1710034065",
            registro_msp="A",
            especialidad="Medicina Familiar",
            centro_salud="Centro de Salud Cayambe",
        )
    assert exc_info.value.codigo == "registro_msp_invalido"


def test_actualizar_perfil_conserva_plan_y_actualiza_pausa() -> None:
    medico = _crear_medico(pausa_silencio_seg=3)
    medico.plan = PlanTipo.PRO

    medico.actualizar_perfil(
        nombres="Dra. María Elena Quishpe",
        cedula="1722345673",
        registro_msp="msp-2026-099",
        especialidad="Medicina General",
        centro_salud="Subcentro Otavalo",
        pausa_silencio_seg=5,
        onboarding_completo=True,
    )

    assert medico.plan == PlanTipo.PRO
    assert medico.cedula == "1722345673"
    assert medico.registro_msp == "MSP-2026-099"
    assert medico.pausa_silencio_seg == 5
    assert medico.onboarding_completo is True


def test_reconstruir_permite_cargar_datos_legados_sin_bloquear_lectura() -> None:
    medico = Medico.reconstruir(
        id=MedicoId(uuid4()),
        nombres="Dra. María Elena Quishpe",
        cedula="1718293041",
        registro_msp="MSP-2026-001",
        especialidad="Medicina Familiar",
        centro_salud="Centro de Salud Cayambe",
    )

    assert medico.cedula == "1718293041"
    assert medico.plan == PlanTipo.ESENCIAL
