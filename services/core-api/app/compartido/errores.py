"""Excepciones puras de dominio y aplicación (sin dependencias de framework)."""

from typing import Any


class ErrorAplicacion(Exception):
    """Error base de dominio o aplicación con código y estado HTTP sugerido."""

    def __init__(
        self,
        mensaje: str,
        codigo: str = "error_aplicacion",
        status_code: int = 400,
        detalle: Any = None,
    ) -> None:
        super().__init__(mensaje)
        self.mensaje = mensaje
        self.codigo = codigo
        self.status_code = status_code
        self.detalle = detalle


class NoAutorizadoError(ErrorAplicacion):
    """Se lanza cuando falta el JWT o es inválido."""

    def __init__(self, mensaje: str = "Token de autenticación inválido o ausente.") -> None:
        super().__init__(
            mensaje=mensaje,
            codigo="no_autorizado",
            status_code=401,
        )


class NoEncontradoError(ErrorAplicacion):
    """Se lanza cuando el recurso solicitado no existe."""

    def __init__(self, mensaje: str = "Recurso no encontrado.") -> None:
        super().__init__(
            mensaje=mensaje,
            codigo="no_encontrado",
            status_code=404,
        )


class ConflictoError(ErrorAplicacion):
    """Se lanza ante violaciones de unicidad o estado incompatible."""

    def __init__(self, mensaje: str = "Conflicto con el estado actual del recurso.") -> None:
        super().__init__(
            mensaje=mensaje,
            codigo="conflicto",
            status_code=409,
        )


class ReglaNegocioError(ErrorAplicacion):
    """Se lanza cuando se incumple una regla del dominio clínico."""

    def __init__(self, mensaje: str, codigo: str = "regla_negocio") -> None:
        super().__init__(
            mensaje=mensaje,
            codigo=codigo,
            status_code=422,
        )
