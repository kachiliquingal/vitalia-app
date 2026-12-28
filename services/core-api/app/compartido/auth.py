"""Middleware y dependencias para validar tokens JWT de Supabase Auth."""

from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from functools import lru_cache
from typing import Any
from uuid import UUID

import jwt
from fastapi import Request, Response
from jwt import PyJWKClient
from starlette.middleware.base import BaseHTTPMiddleware

from app.compartido.config import Configuracion, obtener_configuracion
from app.compartido.errores import NoAutorizadoError
from app.compartido.errores_http import respuesta_error

RUTAS_PUBLICAS = frozenset(
    {
        "/health",
        "/docs",
        "/redoc",
        "/openapi.json",
        "/auth/registro",
        "/auth/login",
        "/auth/recuperar",
    }
)
ALGORITMOS_HMAC = ["HS256"]
ALGORITMOS_JWKS = ["ES256", "RS256"]
AUDIENCIA_PERMITIDA = "authenticated"


@dataclass(frozen=True)
class MedicoAutenticado:
    """Identidad mínima extraída del JWT de Supabase."""

    id: UUID
    email: str | None = None


@lru_cache
def _obtener_jwks_client(jwks_url: str) -> PyJWKClient:
    return PyJWKClient(jwks_url)


def verificar_jwt(token: str, config: Configuracion | None = None) -> MedicoAutenticado:
    """Valida la firma, audiencia, expiración y claims obligatorios de un JWT de Supabase."""
    cfg = config or obtener_configuracion()
    try:
        header = jwt.get_unverified_header(token)
        algoritmo = header.get("alg")
        if algoritmo in ALGORITMOS_HMAC:
            if not cfg.supabase_jwt_secret:
                raise NoAutorizadoError("Secreto JWT de Supabase no configurado.")
            clave: Any = cfg.supabase_jwt_secret
            algoritmos_permitidos = ALGORITMOS_HMAC
        elif algoritmo in ALGORITMOS_JWKS:
            clave = _obtener_jwks_client(cfg.jwks_url).get_signing_key_from_jwt(token).key
            algoritmos_permitidos = ALGORITMOS_JWKS
        else:
            raise NoAutorizadoError("Algoritmo JWT no permitido.")

        payload = jwt.decode(
            token,
            clave,
            algorithms=algoritmos_permitidos,
            audience=AUDIENCIA_PERMITIDA,
            options={"require": ["exp", "sub"]},
        )
        sub = payload.get("sub")
        if not sub:
            raise NoAutorizadoError("El token no contiene identificador de médico (sub).")
        return MedicoAutenticado(id=UUID(sub), email=payload.get("email"))
    except NoAutorizadoError:
        raise
    except Exception as exc:
        raise NoAutorizadoError("Token JWT inválido o expirado.") from exc


class MiddlewareAuthSupabase(BaseHTTPMiddleware):
    """Protege todas las rutas de core-api salvo las rutas públicas de plataforma."""

    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        if request.method == "OPTIONS" or request.url.path in RUTAS_PUBLICAS:
            return await call_next(request)

        encabezado = request.headers.get("Authorization", "")
        if not encabezado.startswith("Bearer "):
            return respuesta_error(
                codigo="no_autorizado",
                mensaje="Se requiere un token Bearer válido en el encabezado Authorization.",
                status_code=401,
            )

        token = encabezado.removeprefix("Bearer ").strip()
        try:
            request.state.medico = verificar_jwt(token)
        except NoAutorizadoError as exc:
            return respuesta_error(exc.codigo, exc.mensaje, exc.status_code)

        return await call_next(request)


def obtener_medico_actual(request: Request) -> MedicoAutenticado:
    """Dependencia FastAPI para recuperar al médico autenticado en cada ruta."""
    medico = getattr(request.state, "medico", None)
    if medico is None:
        raise NoAutorizadoError()
    return medico
