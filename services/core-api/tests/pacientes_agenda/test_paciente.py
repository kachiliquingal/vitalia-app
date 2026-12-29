"""Pruebas unitarias de dominio para Paciente y Antecedente."""

from datetime import UTC, date, datetime, timedelta
from uuid import uuid4

import pytest

from app.compartido.errores import ReglaNegocioError
from app.compartido.ids import MedicoId, PacienteId
from app.contextos.pacientes_agenda.dominio.antecedente import (
    Antecedente,
    SeveridadAntecedente,
    TipoAntecedente,
)
from app.contextos.pacientes_agenda.dominio.paciente import IdiomaTipo, Paciente, SexoTipo


def _crear_paciente(**overrides: object) -> Paciente:
    base: dict[str, object] = {
        "id": PacienteId(uuid4()),
        "medico_id": MedicoId(uuid4()),
        "nombres": "Rosa María Farinango",
        "cedula": "1709123457",
        "fecha_nacimiento": date(1978, 5, 14),
        "sexo": SexoTipo.FEMENINO,
        "idioma": IdiomaTipo.KICHWA,
        "peso_kg": 62.456,
        "talla_m": 1.544,
        "consentimiento_audio": True,
        "consentimiento_audio_en": datetime.now(UTC),
    }
    base.update(overrides)
    return Paciente(**base)  # type: ignore[arg-type]


def test_crea_paciente_valido_y_redondea_medidas_a_dos_decimales() -> None:
    paciente = _crear_paciente()
    assert paciente.cedula == "1709123457"
    assert paciente.peso_kg == 62.46
    assert paciente.talla_m == 1.54
    assert paciente.edad_anios > 40


def test_rechaza_paciente_sin_consentimiento_audio() -> None:
    with pytest.raises(ReglaNegocioError) as exc_info:
        _crear_paciente(consentimiento_audio=False)
    assert exc_info.value.codigo == "consentimiento_audio_requerido"


def test_rechaza_consentimiento_sin_zona_horaria() -> None:
    with pytest.raises(ReglaNegocioError) as exc_info:
        _crear_paciente(consentimiento_audio_en=datetime(2026, 12, 28, 10, 0))
    assert exc_info.value.codigo == "consentimiento_audio_invalido"


@pytest.mark.parametrize("talla_invalida", [0.30, 2.60, 0.0, True, float("nan")])
def test_rechaza_talla_fuera_de_rango_sql(talla_invalida: object) -> None:
    with pytest.raises(ReglaNegocioError) as exc_info:
        _crear_paciente(talla_m=talla_invalida)
    assert exc_info.value.codigo == "talla_m_invalido"


def test_rechaza_fecha_nacimiento_futura() -> None:
    with pytest.raises(ReglaNegocioError) as exc_info:
        _crear_paciente(fecha_nacimiento=date.today() + timedelta(days=1))
    assert exc_info.value.codigo == "fecha_nacimiento_invalida"


def test_reconstruir_permite_cargar_datos_legados() -> None:
    paciente = Paciente.reconstruir(
        id=PacienteId(uuid4()),
        medico_id=MedicoId(uuid4()),
        numero_hc="HC-0001",
        nombres="Rosa María Farinango",
        cedula="1709123456",
        fecha_nacimiento=date(1978, 5, 14),
        sexo=SexoTipo.FEMENINO,
        idioma=IdiomaTipo.KICHWA,
        consentimiento_audio=True,
        consentimiento_audio_en=datetime.now(UTC),
    )
    assert paciente.numero_hc == "HC-0001"
    assert paciente.cedula == "1709123456"


def test_antecedente_normaliza_descripcion_y_valida_severidad() -> None:
    ant = Antecedente(
        id=uuid4(),
        paciente_id=PacienteId(uuid4()),
        medico_id=MedicoId(uuid4()),
        tipo=TipoAntecedente.ALERGIA,
        descripcion="  Penicilina  ",
        severidad=SeveridadAntecedente.GRAVE,
    )
    assert ant.descripcion == "Penicilina"
    assert ant.severidad == SeveridadAntecedente.GRAVE
