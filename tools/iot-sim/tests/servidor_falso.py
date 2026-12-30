"""core-api simulado con httpx.MockTransport para probar el cliente sin red."""

import json
from dataclasses import dataclass, field

import httpx

EMAIL = "maria.quishpe@vitalia.ec"
PASSWORD = "clave-de-prueba"
CONSULTA = "0b9e4f6a-2c3d-4e5f-8a7b-1c2d3e4f5a6b"


@dataclass
class CoreApiFalso:
    """Imita las rutas de core-api que usa el simulador."""

    consulta_activa: str | None = CONSULTA
    tokens_validos: set[str] = field(default_factory=set)
    respuestas_post: list[int] = field(default_factory=list)
    caido: bool = False
    busquedas_sin_consulta: int = 0  # cuántas búsquedas responden 404 antes de haber consulta
    logins: int = 0
    lecturas: list[dict[str, object]] = field(default_factory=list)
    rutas: list[str] = field(default_factory=list)

    def vencer_tokens(self) -> None:
        self.tokens_validos.clear()

    def _error(self, estado: int, codigo: str) -> httpx.Response:
        cuerpo = {"error": {"codigo": codigo, "mensaje": codigo, "detalle": None}}
        return httpx.Response(estado, json=cuerpo)

    def __call__(self, peticion: httpx.Request) -> httpx.Response:
        self.rutas.append(f"{peticion.method} {peticion.url.path}")
        if self.caido:
            raise httpx.ConnectError("conexión rechazada", request=peticion)
        if peticion.url.path == "/auth/login":
            datos = json.loads(peticion.content)
            if (datos["email"], datos["password"]) != (EMAIL, PASSWORD):
                return self._error(401, "credenciales_invalidas")
            self.logins += 1
            token = f"token-{self.logins}"
            self.tokens_validos.add(token)
            return httpx.Response(200, json={"access_token": token, "expires_in": 3600})

        token = peticion.headers.get("Authorization", "").removeprefix("Bearer ")
        if token not in self.tokens_validos:
            return self._error(401, "no_autorizado")

        if peticion.url.path == "/consultas/activa":
            if self.busquedas_sin_consulta > 0:
                self.busquedas_sin_consulta -= 1
                return self._error(404, "no_encontrado")
            if self.consulta_activa is None:
                return self._error(404, "no_encontrado")
            return httpx.Response(200, json={"id": self.consulta_activa, "estado": "en_curso"})

        if peticion.method == "POST" and peticion.url.path.endswith("/signos"):
            if self.respuestas_post:
                estado = self.respuestas_post.pop(0)
                if estado != 201:
                    return self._error(
                        estado,
                        {
                            404: "no_encontrado",
                            409: "consulta_no_activa",
                            422: "lectura_invalida",
                            500: "error_interno",
                        }[estado],
                    )
            lectura = json.loads(peticion.content)
            self.lecturas.append(lectura)
            alertas = []
            if (lectura.get("temperatura_c") or 0) >= 38.1:
                alertas.append({"codigo": "fiebre", "severidad": "moderada", "mensaje": "Fiebre"})
            return httpx.Response(201, json={"id": "x", "alertas": alertas, "validada_en": None})

        return self._error(404, "no_encontrado")


def crear_cliente_http(servidor: CoreApiFalso) -> httpx.Client:
    return httpx.Client(base_url="http://core-api.test", transport=httpx.MockTransport(servidor))
