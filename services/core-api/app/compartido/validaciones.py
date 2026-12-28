"""Validaciones puras compartidas entre contextos (sin dependencias de framework)."""

from app.compartido.errores import ReglaNegocioError

COEFICIENTES_CEDULA = (2, 1, 2, 1, 2, 1, 2, 1, 2)


def validar_cedula_ecuatoriana(cedula: str) -> str:
    """Valida una cédula ecuatoriana de 10 dígitos usando el algoritmo módulo 10."""
    if not isinstance(cedula, str):
        raise ReglaNegocioError("La cédula debe ser una cadena de texto.", codigo="cedula_invalida")

    limpia = cedula.strip()
    if len(limpia) != 10 or not limpia.isdigit():
        raise ReglaNegocioError(
            "La cédula debe tener exactamente 10 dígitos numéricos.",
            codigo="cedula_invalida",
        )

    provincia = int(limpia[:2])
    if not (1 <= provincia <= 24 or provincia == 30):
        raise ReglaNegocioError(
            "El código de provincia de la cédula no es válido.",
            codigo="cedula_invalida",
        )

    tercer_digito = int(limpia[2])
    if tercer_digito >= 6:
        raise ReglaNegocioError(
            "El tercer dígito de la cédula no corresponde a una persona natural.",
            codigo="cedula_invalida",
        )

    suma = 0
    for digito_char, coef in zip(limpia[:9], COEFICIENTES_CEDULA, strict=True):
        producto = int(digito_char) * coef
        if producto >= 10:
            producto -= 9
        suma += producto

    digito_verificador = (10 - (suma % 10)) % 10
    if digito_verificador != int(limpia[9]):
        raise ReglaNegocioError(
            "El dígito verificador de la cédula ecuatoriana es incorrecto.",
            codigo="cedula_invalida",
        )

    return limpia
