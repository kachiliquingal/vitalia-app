"""Excepciones base y manejo estándar de errores JSON en FastAPI."""

from typing import Any

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


class ErrorAplicacion(Exception):
    """Error base de dominio o aplicación con código y estado HTTP."""

    def __init__(
        self,
        mensaje: str,
        codigo: str = "error_aplicacion",
        status_code: int = status.HTTP_400_BAD_REQUEST,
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
            status_code=status.HTTP_401_UNAUTHORIZED,
        )


class NoEncontradoError(ErrorAplicacion):
    """Se lanza cuando el recurso solicitado no existe."""

    def __init__(self, mensaje: str = "Recurso no encontrado.") -> None:
        super().__init__(
            mensaje=mensaje,
            codigo="no_encontrado",
            status_code=status.HTTP_404_NOT_FOUND,
        )


class ConflictoError(ErrorAplicacion):
    """Se lanza ante violaciones de unicidad o estado incompatible."""

    def __init__(self, mensaje: str = "Conflicto con el estado actual del recurso.") -> None:
        super().__init__(
            mensaje=mensaje,
            codigo="conflicto",
            status_code=status.HTTP_409_CONFLICT,
        )


class ReglaNegocioError(ErrorAplicacion):
    """Se lanza cuando se incumple una regla del dominio clínico."""

    def __init__(self, mensaje: str, codigo: str = "regla_negocio") -> None:
        super().__init__(
            mensaje=mensaje,
            codigo=codigo,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        )


def respuesta_error(
    codigo: str,
    mensaje: str,
    status_code: int,
    detalle: Any = None,
) -> JSONResponse:
    """Construye la respuesta JSON estándar de error de core-api."""
    return JSONResponse(
        status_code=status_code,
        content={"error": {"codigo": codigo, "mensaje": mensaje, "detalle": detalle}},
    )


def registrar_manejadores_errores(app: FastAPI) -> None:
    """Registra los manejadores globales de excepciones en la app FastAPI."""

    @app.exception_handler(ErrorAplicacion)
    async def manejar_error_aplicacion(_: Request, exc: ErrorAplicacion) -> JSONResponse:
        return respuesta_error(exc.codigo, exc.mensaje, exc.status_code, exc.detalle)

    @app.exception_handler(RequestValidationError)
    async def manejar_error_validacion(_: Request, exc: RequestValidationError) -> JSONResponse:
        return respuesta_error(
            codigo="validacion_invalida",
            mensaje="Los datos enviados no cumplen con el formato esperado.",
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detalle=exc.errors(),
        )

    @app.exception_handler(HTTPException)
    async def manejar_http_exception(_: Request, exc: HTTPException) -> JSONResponse:
        return respuesta_error(
            codigo=f"http_{exc.status_code}",
            mensaje=str(exc.detail),
            status_code=exc.status_code,
        )
