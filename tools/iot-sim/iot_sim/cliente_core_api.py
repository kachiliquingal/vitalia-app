"""Cliente HTTP del simulador hacia core-api (contrato `packages/contracts/openapi.yaml`).

Flujo de cada envío:
1. Inicia sesión con `POST /auth/login` (usuario demo) y guarda el access token.
2. Busca la consulta activa del médico con `GET /consultas/activa`.
3. Envía la lectura con `POST /consultas/{consulta_id}/signos`.

Si el token vence (401) vuelve a iniciar sesión una vez. Si la consulta terminó o
cambió (404 o 409 al enviar) busca de nuevo la consulta activa una vez.
"""

from typing import Any

import httpx


class ErrorCoreApi(Exception):
    """Error base del cliente de core-api."""


class CredencialesInvalidas(ErrorCoreApi):
    """El usuario o la contraseña del simulador no son válidos (no tiene sentido reintentar)."""


class SinConsultaActiva(ErrorCoreApi):
    """El médico no tiene una consulta en curso o en diálogo."""


class LecturaRechazada(ErrorCoreApi):
    """core-api rechazó la lectura (422); se descarta y se sigue con la siguiente."""


class CoreApiNoDisponible(ErrorCoreApi):
    """core-api no responde o respondió con un error del servidor."""


def _mensaje_error(respuesta: httpx.Response) -> str:
    try:
        error = respuesta.json().get("error", {})
        return f"{error.get('codigo', 'error')}: {error.get('mensaje', respuesta.text)}"
    except (ValueError, AttributeError):
        return f"HTTP {respuesta.status_code}"


class ClienteCoreApi:
    """Envía lecturas a core-api con un token válido."""

    def __init__(
        self,
        base_url: str,
        email: str,
        password: str,
        *,
        timeout_seg: float = 10.0,
        cliente: httpx.Client | None = None,
    ) -> None:
        self._email = email
        self._password = password
        self._http = cliente or httpx.Client(base_url=base_url.rstrip("/"), timeout=timeout_seg)
        self._token: str | None = None
        self._consulta_id: str | None = None

    @property
    def consulta_id(self) -> str | None:
        return self._consulta_id

    def cerrar(self) -> None:
        self._http.close()

    def _solicitar(self, metodo: str, ruta: str, **kwargs: Any) -> httpx.Response:
        try:
            respuesta = self._http.request(metodo, ruta, **kwargs)
        except httpx.HTTPError as exc:
            raise CoreApiNoDisponible(f"No se pudo conectar con core-api ({exc}).") from exc
        if respuesta.status_code >= 500:
            raise CoreApiNoDisponible(f"core-api respondió {_mensaje_error(respuesta)}.")
        return respuesta

    def _cabeceras(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self._token}"}

    def iniciar_sesion(self) -> None:
        respuesta = self._solicitar(
            "POST", "/auth/login", json={"email": self._email, "password": self._password}
        )
        token = respuesta.json().get("access_token") if respuesta.status_code == 200 else None
        if not token:
            raise CredencialesInvalidas(
                f"No se pudo iniciar sesión como {self._email}: "
                f"{_mensaje_error(respuesta).rstrip('.')}."
            )
        self._token = token

    def _con_sesion(self, metodo: str, ruta: str, **kwargs: Any) -> httpx.Response:
        """Hace la petición con token; si vence (401) inicia sesión otra vez y reintenta."""
        if self._token is None:
            self.iniciar_sesion()
        respuesta = self._solicitar(metodo, ruta, headers=self._cabeceras(), **kwargs)
        if respuesta.status_code == 401:
            self.iniciar_sesion()
            respuesta = self._solicitar(metodo, ruta, headers=self._cabeceras(), **kwargs)
        return respuesta

    def buscar_consulta_activa(self) -> str:
        respuesta = self._con_sesion("GET", "/consultas/activa")
        if respuesta.status_code == 404:
            self._consulta_id = None
            raise SinConsultaActiva("El médico no tiene una consulta activa.")
        if respuesta.status_code != 200:
            raise CoreApiNoDisponible(f"Respuesta inesperada: {_mensaje_error(respuesta)}.")
        self._consulta_id = str(respuesta.json()["id"])
        return self._consulta_id

    def _publicar(self, lectura: dict[str, object]) -> httpx.Response:
        consulta_id = self._consulta_id or self.buscar_consulta_activa()
        return self._con_sesion("POST", f"/consultas/{consulta_id}/signos", json=lectura)

    def enviar_lectura(self, lectura: dict[str, object]) -> dict[str, Any]:
        """Envía la lectura y devuelve la lectura guardada (con sus alertas)."""
        respuesta = self._publicar(lectura)
        if respuesta.status_code in (404, 409):
            # La consulta se cerró o es otra: se busca la activa una sola vez.
            self._consulta_id = None
            respuesta = self._publicar(lectura)
        if respuesta.status_code == 201:
            return respuesta.json()
        if respuesta.status_code == 422:
            raise LecturaRechazada(_mensaje_error(respuesta))
        if respuesta.status_code in (404, 409):
            self._consulta_id = None
            raise SinConsultaActiva(_mensaje_error(respuesta))
        raise CoreApiNoDisponible(f"Respuesta inesperada: {_mensaje_error(respuesta)}.")

    # --- Consultas de apoyo para la prueba de punta a punta (`python -m iot_sim.demo`) ---

    def _json(self, respuesta: httpx.Response, *esperados: int) -> Any:
        if respuesta.status_code not in esperados:
            raise ErrorCoreApi(_mensaje_error(respuesta))
        return respuesta.json()

    def obtener_consulta_activa(self) -> dict[str, Any] | None:
        """La consulta en curso o en diálogo del médico, o `None` si no tiene."""
        respuesta = self._con_sesion("GET", "/consultas/activa")
        if respuesta.status_code == 404:
            return None
        return self._json(respuesta, 200)

    def listar_agenda(self) -> list[dict[str, Any]]:
        """Consultas de hoy del médico (`GET /agenda`)."""
        return self._json(self._con_sesion("GET", "/agenda"), 200)

    def iniciar_consulta(self, consulta_id: str) -> dict[str, Any]:
        """Pasa una consulta programada a `en_curso` (`POST /consultas/{id}/iniciar`)."""
        return self._json(self._con_sesion("POST", f"/consultas/{consulta_id}/iniciar"), 200)

    def obtener_paciente(self, paciente_id: str) -> dict[str, Any]:
        return self._json(self._con_sesion("GET", f"/pacientes/{paciente_id}"), 200)

    def listar_signos(self, consulta_id: str) -> list[dict[str, Any]]:
        """Lecturas guardadas de la consulta, de la más antigua a la más reciente."""
        return self._json(self._con_sesion("GET", f"/consultas/{consulta_id}/signos"), 200)

    def validar_signos(self, consulta_id: str) -> dict[str, Any]:
        """El médico valida las lecturas pendientes (`POST .../signos/validar`)."""
        ruta = f"/consultas/{consulta_id}/signos/validar"
        return self._json(self._con_sesion("POST", ruta), 200)
