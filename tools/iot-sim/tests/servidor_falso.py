"""core-api simulado con httpx.MockTransport para probar el cliente sin red."""

import json
from dataclasses import dataclass, field

import httpx

EMAIL = "maria.quishpe@vitalia.ec"
PASSWORD = "clave-de-prueba"
CONSULTA = "0b9e4f6a-2c3d-4e5f-8a7b-1c2d3e4f5a6b"
PACIENTE = "7c1d2e3f-4a5b-4c6d-8e7f-9a0b1c2d3e4f"
AGENDADA = "1a2b3c4d-5e6f-4a7b-8c9d-0e1f2a3b4c5d"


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
    guardadas: list[dict[str, object]] = field(default_factory=list)
    agenda: list[dict[str, object]] = field(default_factory=list)
    rutas: list[str] = field(default_factory=list)

    def vencer_tokens(self) -> None:
        self.tokens_validos.clear()

    def _consulta(self, consulta_id: str) -> dict[str, object]:
        return {"id": consulta_id, "paciente_id": PACIENTE, "estado": "en_curso"}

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
            return httpx.Response(200, json=self._consulta(self.consulta_activa))

        if peticion.url.path == "/agenda":
            return httpx.Response(200, json=self.agenda)

        if peticion.method == "POST" and peticion.url.path.endswith("/iniciar"):
            consulta_id = peticion.url.path.split("/")[2]
            for cita in self.agenda:
                if cita["consulta_id"] == consulta_id:
                    cita["estado"] = "en_curso"
                    self.consulta_activa = consulta_id
                    return httpx.Response(200, json=self._consulta(consulta_id))
            return self._error(404, "no_encontrado")

        if peticion.url.path.startswith("/pacientes/"):
            return httpx.Response(200, json={"id": PACIENTE, "nombres": "Juan Carlos Quilumba"})

        if peticion.method == "GET" and peticion.url.path.endswith("/signos"):
            return httpx.Response(200, json=self.guardadas)

        if peticion.method == "POST" and peticion.url.path.endswith("/signos/validar"):
            pendientes = [g for g in self.guardadas if g["validada_en"] is None]
            for guardada in pendientes:
                guardada["validada_en"] = "2026-12-30T15:05:00Z"
            return httpx.Response(
                200, json={"validadas": len(pendientes), "lecturas": self.guardadas}
            )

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
            guardada = {
                "id": f"lectura-{len(self.guardadas) + 1}",
                "consulta_id": self.consulta_activa,
                "validada_en": None,
                "alertas": alertas,
                **lectura,
            }
            self.guardadas.append(guardada)
            return httpx.Response(201, json=guardada)

        return self._error(404, "no_encontrado")


def crear_cliente_http(servidor: CoreApiFalso) -> httpx.Client:
    return httpx.Client(base_url="http://core-api.test", transport=httpx.MockTransport(servidor))
