"""Pruebas unitarias de LineaReceta y cruce automático contra alergias."""

from uuid import uuid4

import pytest

from app.compartido.errores import ReglaNegocioError
from app.compartido.ids import ConsultaId, MedicoId
from app.contextos.atencion_clinica.dominio.receta import (
    LineaReceta,
    MedicoNoAutorizadoRecetaError,
    detectar_alergias_coincidentes,
)


def test_detecta_alergia_directa_y_por_familia_farmacologica() -> None:
    alergias = ["Penicilina", "Ibuprofeno"]

    assert detectar_alergias_coincidentes("Amoxicilina 500 mg", alergias) == ("Penicilina",)
    assert detectar_alergias_coincidentes("Naproxeno", alergias) == ("Ibuprofeno",)
    assert detectar_alergias_coincidentes("Paracetamol", alergias) == ()


def test_linea_receta_marca_alerta_y_exige_aceptacion_del_medico_dueno() -> None:
    medico_id = MedicoId(uuid4())
    otro_medico = MedicoId(uuid4())
    consulta_id = ConsultaId(uuid4())

    linea = LineaReceta.crear(
        consulta_id=consulta_id,
        medico_id=medico_id,
        medicamento="Amoxicilina",
        concentracion="500 mg",
        via="Oral",
        frecuencia="Cada 8 horas",
        duracion="7 días",
        alergias_activas=["Penicilina"],
    )

    assert linea.alerta_alergia is True
    assert linea.alerta_aceptada_por_medico is False
    assert linea.requiere_confirmacion_alergia is True

    with pytest.raises(MedicoNoAutorizadoRecetaError) as exc_auth:
        linea.aceptar_alerta_alergia(otro_medico)
    assert exc_auth.value.status_code == 403

    linea.aceptar_alerta_alergia(medico_id)
    assert linea.alerta_aceptada_por_medico is True
    assert linea.requiere_confirmacion_alergia is False


def test_linea_receta_sin_alergia_no_permite_aceptar_alerta_inexistente() -> None:
    medico_id = MedicoId(uuid4())
    linea = LineaReceta.crear(
        consulta_id=ConsultaId(uuid4()),
        medico_id=medico_id,
        medicamento="Paracetamol",
        frecuencia="Cada 8 horas",
        duracion="5 días",
        alergias_activas=["Penicilina"],
    )
    assert linea.alerta_alergia is False
    assert linea.requiere_confirmacion_alergia is False

    with pytest.raises(ReglaNegocioError) as exc_info:
        linea.aceptar_alerta_alergia(medico_id)
    assert exc_info.value.codigo == "sin_alerta_alergia"
