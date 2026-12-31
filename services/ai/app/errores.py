from http import HTTPStatus
from typing import Any

from fastapi import FastAPI, HTTPException, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.contratos import DetalleError, RespuestaError


class ErrorServicioIA(Exception):
    def __init__(
        self,
        *,
        codigo: str,
        mensaje: str,
        status_code: int,
        detalle: dict[str, Any] | list[Any] | str | None = None,
    ) -> None:
        super().__init__(mensaje)
        self.codigo = codigo
        self.mensaje = mensaje
        self.status_code = status_code
        self.detalle = detalle

    def a_respuesta_error(self) -> RespuestaError:
        return RespuestaError(
            error=DetalleError(
                codigo=self.codigo,
                mensaje=self.mensaje,
                detalle=self.detalle,
            )
        )


class ErrorAudioTemporalNoEncontrado(ErrorServicioIA):
    def __init__(self) -> None:
        super().__init__(
            codigo="audio_temporal_no_encontrado",
            mensaje="El Audio Temporal indicado no existe o expiró en Redis.",
            status_code=HTTPStatus.NOT_FOUND,
        )


class ErrorAudioTemporalInvalido(ErrorServicioIA):
    def __init__(self) -> None:
        super().__init__(
            codigo="audio_temporal_invalido",
            mensaje="El contenido del Audio Temporal está vacío o no pudo decodificarse.",
            status_code=HTTPStatus.UNPROCESSABLE_ENTITY,
        )


class ErrorReferenciaAudioInvalida(ErrorServicioIA):
    def __init__(self) -> None:
        super().__init__(
            codigo="validacion_invalida",
            mensaje="Los datos enviados no cumplen con el formato esperado.",
            status_code=HTTPStatus.UNPROCESSABLE_ENTITY,
            detalle={"campo": "audio_ref"},
        )


class ErrorAlmacenAudioNoDisponible(ErrorServicioIA):
    def __init__(self) -> None:
        super().__init__(
            codigo="servicio_no_disponible",
            mensaje="El almacén de Audio Temporal en Redis no está disponible.",
            status_code=HTTPStatus.SERVICE_UNAVAILABLE,
        )


class ErrorAsrKichwaBloqueado(ErrorServicioIA):
    def __init__(self) -> None:
        super().__init__(
            codigo="asr_kichwa_bloqueado_sprint1",
            mensaje=(
                "El reconocimiento de voz en Kichwa está bloqueado en Sprint 1 según ADR-0003."
            ),
            status_code=HTTPStatus.NOT_IMPLEMENTED,
        )


class ErrorModeloNoDisponible(ErrorServicioIA):
    def __init__(
        self,
        mensaje: str = "El modelo local de transcripción no está disponible.",
    ) -> None:
        super().__init__(
            codigo="modelo_no_disponible",
            mensaje=mensaje,
            status_code=HTTPStatus.SERVICE_UNAVAILABLE,
        )


def respuesta_json_error(error: RespuestaError, status_code: int) -> JSONResponse:
    return JSONResponse(status_code=status_code, content=error.model_dump())


def _limpiar_errores_validacion(errores: list[Any]) -> list[dict[str, Any]]:
    # Excluye 'input' y 'ctx' para no exponer posibles datos clínicos (LOPDP)
    # ni objetos de excepción no serializables en JSON.
    limpios = [
        {clave: valor for clave, valor in item.items() if clave not in {"input", "ctx", "url"}}
        for item in errores
        if isinstance(item, dict)
    ]
    return jsonable_encoder(limpios)


def registrar_manejadores_errores(app: FastAPI) -> None:
    @app.exception_handler(ErrorServicioIA)
    async def manejar_error_servicio(_: Request, exc: ErrorServicioIA) -> JSONResponse:
        return respuesta_json_error(exc.a_respuesta_error(), exc.status_code)

    @app.exception_handler(RequestValidationError)
    async def manejar_error_validacion(_: Request, exc: RequestValidationError) -> JSONResponse:
        error = RespuestaError(
            error=DetalleError(
                codigo="validacion_invalida",
                mensaje="Los datos enviados no cumplen con el formato esperado.",
                detalle=_limpiar_errores_validacion(list(exc.errors())),
            )
        )
        return respuesta_json_error(error, HTTPStatus.UNPROCESSABLE_ENTITY)

    @app.exception_handler(HTTPException)
    async def manejar_http_exception(_: Request, exc: HTTPException) -> JSONResponse:
        error = RespuestaError(
            error=DetalleError(
                codigo=f"http_{exc.status_code}",
                mensaje=str(exc.detail),
                detalle=None,
            )
        )
        return respuesta_json_error(error, exc.status_code)
