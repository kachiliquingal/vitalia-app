"""Pruebas del validador compartido de cédula ecuatoriana."""

import pytest

from app.compartido.errores import ReglaNegocioError
from app.compartido.validaciones import validar_cedula_ecuatoriana


@pytest.mark.parametrize("cedula", ["1710034065", "1722345673", "3012345678", " 1710034065 "])
def test_acepta_cedulas_ecuatorianas_validas(cedula: str) -> None:
    assert validar_cedula_ecuatoriana(cedula) == cedula.strip()


@pytest.mark.parametrize(
    "cedula_invalida",
    [
        "",
        "12345",
        "171003406A",
        "0010034065",
        "2510034065",
        "1760034065",
        "1710034064",
    ],
)
def test_rechaza_cedulas_ecuatorianas_invalidas(cedula_invalida: str) -> None:
    with pytest.raises(ReglaNegocioError) as exc_info:
        validar_cedula_ecuatoriana(cedula_invalida)
    assert exc_info.value.codigo == "cedula_invalida"
