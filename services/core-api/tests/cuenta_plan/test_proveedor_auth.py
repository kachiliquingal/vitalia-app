"""Pruebas unitarias del adaptador HTTP hacia Supabase Auth."""

import httpx
import pytest

from app.compartido.config import Configuracion
from app.compartido.errores import ErrorAplicacion
from app.contextos.cuenta_plan.infraestructura.proveedor_supabase_auth import (
    ProveedorSupabaseAuth,
)


def test_respuesta_no_json_de_supabase_devuelve_503(monkeypatch: pytest.MonkeyPatch) -> None:
    def _post_html(*args: object, **kwargs: object) -> httpx.Response:
        return httpx.Response(502, text="<html>Bad Gateway</html>")

    monkeypatch.setattr(httpx, "post", _post_html)
    proveedor = ProveedorSupabaseAuth(
        Configuracion(supabase_url="http://127.0.0.1:54321", supabase_anon_key="test-key")
    )

    with pytest.raises(ErrorAplicacion) as exc_info:
        proveedor.iniciar_sesion("maria.quishpe@vitalia.ec", "VitaliaLocal2026!")

    assert exc_info.value.status_code == 503
    assert exc_info.value.codigo == "auth_no_disponible"
