"""Manejadores globales y respuestas JSON estándar de error para FastAPI."""

from typing import Any

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.compartido.errores import ErrorAplicacion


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
