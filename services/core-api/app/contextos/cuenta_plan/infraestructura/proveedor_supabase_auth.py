"""Adaptador HTTP hacia Supabase Auth (GoTrue) para registro, login y recuperación."""

from typing import Any
from uuid import UUID

import httpx

from app.compartido.config import Configuracion
from app.compartido.errores import ConflictoError, ErrorAplicacion, NoAutorizadoError
from app.compartido.ids import MedicoId
from app.contextos.cuenta_plan.dominio.puertos import SesionAuth


class ProveedorSupabaseAuth:
    """Implementación de ProveedorAuthPort usando la API REST de Supabase Auth."""

    def __init__(self, config: Configuracion, timeout_seg: float = 10.0) -> None:
        self._base_url = f"{config.supabase_url.rstrip('/')}/auth/v1"
        self._anon_key = config.supabase_anon_key
        self._timeout = timeout_seg

    def _headers(self) -> dict[str, str]:
        if not self._anon_key:
            raise ErrorAplicacion(
                mensaje="Clave pública (SUPABASE_ANON_KEY) no configurada en core-api.",
                codigo="configuracion_auth_incompleta",
                status_code=503,
            )
        return {"apikey": self._anon_key, "Content-Type": "application/json"}

    def _post(self, ruta: str, payload: dict[str, Any]) -> dict[str, Any]:
        url = f"{self._base_url}{ruta}"
        try:
            respuesta = httpx.post(
                url,
                headers=self._headers(),
                json=payload,
                timeout=self._timeout,
            )
        except httpx.HTTPError as exc:
            raise ErrorAplicacion(
                mensaje="No se pudo conectar con el servicio de autenticación.",
                codigo="auth_no_disponible",
                status_code=503,
            ) from exc

        datos: dict[str, Any] = {}
        if respuesta.content:
            try:
                cuerpo = respuesta.json()
            except ValueError as exc:
                raise ErrorAplicacion(
                    mensaje="Respuesta inválida del servicio de autenticación.",
                    codigo="auth_no_disponible",
                    status_code=503,
                ) from exc
            if isinstance(cuerpo, dict):
                datos = cuerpo
        if respuesta.status_code >= 400:
            mensaje = (
                datos.get("msg")
                or datos.get("error_description")
                or datos.get("message")
                or "Error en el servicio de autenticación."
            )
            if respuesta.status_code in (400, 401):
                if "already registered" in str(mensaje).lower():
                    raise ConflictoError("Ya existe una cuenta registrada con ese correo.")
                raise NoAutorizadoError(str(mensaje))
            if respuesta.status_code == 422:
                if "already registered" in str(mensaje).lower():
                    raise ConflictoError("Ya existe una cuenta registrada con ese correo.")
                raise ErrorAplicacion(str(mensaje), codigo="auth_invalido", status_code=422)
            raise ErrorAplicacion(
                mensaje=str(mensaje),
                codigo="error_auth",
                status_code=respuesta.status_code,
            )
        return datos

    def registrar(self, email: str, password: str) -> SesionAuth:
        datos = self._post("/signup", {"email": email, "password": password})
        usuario = datos.get("user") or datos
        user_id = usuario.get("id")
        if not user_id:
            raise ErrorAplicacion(
                mensaje="Respuesta inesperada de Supabase Auth al registrar cuenta.",
                codigo="error_auth",
                status_code=502,
            )
        return SesionAuth(
            medico_id=MedicoId(UUID(str(user_id))),
            email=str(usuario.get("email") or email),
            access_token=datos.get("access_token"),
            refresh_token=datos.get("refresh_token"),
            expires_in=datos.get("expires_in"),
        )

    def iniciar_sesion(self, email: str, password: str) -> SesionAuth:
        datos = self._post(
            "/token?grant_type=password",
            {"email": email, "password": password},
        )
        usuario = datos.get("user") or {}
        user_id = usuario.get("id")
        if not user_id or not datos.get("access_token"):
            raise NoAutorizadoError("Credenciales inválidas.")
        return SesionAuth(
            medico_id=MedicoId(UUID(str(user_id))),
            email=str(usuario.get("email") or email),
            access_token=str(datos["access_token"]),
            refresh_token=datos.get("refresh_token"),
            expires_in=datos.get("expires_in"),
        )

    def recuperar_contrasena(self, email: str) -> None:
        self._post("/recover", {"email": email})
