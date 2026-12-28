"""Errores del dominio de Signos Vitales."""

from app.compartido.errores import ErrorAplicacion, ReglaNegocioError


class LecturaInvalidaError(ReglaNegocioError):
    """La lectura trae un valor imposible o incoherente (por ejemplo, en el ingreso manual)."""

    def __init__(self, mensaje: str, campo: str | None = None) -> None:
        super().__init__(mensaje, codigo="lectura_invalida")
        self.campo = campo
        self.detalle = {"campo": campo} if campo else None


class SignosYaValidadosError(ReglaNegocioError):
    """El médico ya validó estos signos vitales y no se pueden validar otra vez."""

    def __init__(self) -> None:
        super().__init__(
            "Los signos vitales ya fueron validados por el médico.",
            codigo="signos_ya_validados",
        )


class MedicoNoAutorizadoError(ErrorAplicacion):
    """Solo el médico de la consulta puede validar sus signos vitales."""

    def __init__(self) -> None:
        super().__init__(
            "Solo el médico de la consulta puede validar estos signos vitales.",
            codigo="medico_no_autorizado",
            status_code=403,
        )


class SensorNoDisponibleError(ErrorAplicacion):
    """El sensor está desconectado o no respondió a tiempo."""

    def __init__(self, mensaje: str = "El sensor no está disponible.") -> None:
        super().__init__(mensaje, codigo="sensor_no_disponible", status_code=503)
