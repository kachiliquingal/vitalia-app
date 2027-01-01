from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.catalogo_frases import (
    buscar_frase_plan_b,
    cargar_archivo_catalogo,
    obtener_glosario_clinico,
)
from app.contratos import (
    CategoriaFrasePlanB,
    IdiomaKinti,
    RespuestaCatalogoFrases,
    RespuestaError,
)
from app.main import app, obtener_lector_audio, obtener_transcriptor


def test_catalogo_plan_b_cumple_rango_categorias_unicidad_y_ortografia_kichwa() -> None:
    catalogo = cargar_archivo_catalogo()
    assert cargar_archivo_catalogo() is catalogo
    assert 40 <= len(catalogo.frases) <= 60
    assert "Kichwa ecuatoriano unificado" in catalogo.variante_kichwa
    assert catalogo.validacion.referencia_adr == "ADR-0003"
    assert "trivocálico" in catalogo.validacion.limitaciones_dialectales

    ids = [frase.id for frase in catalogo.frases]
    textos_es = [frase.texto_espanol for frase in catalogo.frases]
    textos_ki = [frase.texto_kichwa for frase in catalogo.frases]
    assert len(ids) == len(set(ids))
    assert len(textos_es) == len(set(textos_es))
    assert len(textos_ki) == len(set(textos_ki))

    categorias_presentes = {frase.categoria for frase in catalogo.frases}
    assert categorias_presentes == set(CategoriaFrasePlanB)

    por_id = {frase.id: frase for frase in catalogo.frases}
    ejemplo_openapi = por_id["anamnesis_dolor_fiebre_01"]
    assert ejemplo_openapi.categoria == CategoriaFrasePlanB.ANAMNESIS
    assert ejemplo_openapi.texto_espanol == "¿Desde cuándo tiene dolor y fiebre?"
    assert ejemplo_openapi.texto_kichwa == "Haykapmantatak nanaytapash rupaytapash charinki"

    grafias_surenas_no_permitidas = {"q", "e", "o", "'"}
    for frase in catalogo.frases:
        minusculas = set(frase.texto_kichwa.lower())
        assert minusculas.isdisjoint(grafias_surenas_no_permitidas), frase.id


def test_glosario_clinico_kichwa_carga_reglas_terminos_y_ejemplos_posologia() -> None:
    glosario = obtener_glosario_clinico()
    assert obtener_glosario_clinico() is glosario
    assert len(glosario.reglas_ortograficas) >= 3
    assert len(glosario.terminos) >= 25
    assert len(glosario.ejemplos_few_shot) >= 3

    mapa_terminos = {item.espanol: item.kichwa for item in glosario.terminos}
    assert mapa_terminos["medicamento"] == "hanpi"
    assert mapa_terminos["cada 8 horas"] == "sapa pusak pachapi"
    assert mapa_terminos["por 3 días"] == "kimsa punllakama"
    assert any("500 mg" in ejemplo.kichwa for ejemplo in glosario.ejemplos_few_shot)


def test_get_frases_devuelve_catalogo_completo_y_filtra_por_categoria() -> None:
    cliente = TestClient(app)

    respuesta_total = cliente.get("/frases")
    assert respuesta_total.status_code == 200
    catalogo_total = RespuestaCatalogoFrases.model_validate(respuesta_total.json())
    assert 40 <= catalogo_total.total <= 60
    assert catalogo_total.total == len(catalogo_total.frases)

    acumulado_categorias = 0
    for categoria in CategoriaFrasePlanB:
        respuesta = cliente.get("/frases", params={"categoria": categoria.value})
        assert respuesta.status_code == 200
        filtrado = RespuestaCatalogoFrases.model_validate(respuesta.json())
        assert filtrado.total > 0
        assert filtrado.total == len(filtrado.frases)
        assert all(frase.categoria == categoria for frase in filtrado.frases)
        acumulado_categorias += filtrado.total

    assert acumulado_categorias == catalogo_total.total


def test_get_frases_responde_422_en_categoria_invalida_sin_exponer_input() -> None:
    cliente = TestClient(app)
    valor_invalido = "cirugia_experimental_secreta"

    respuesta = cliente.get("/frases", params={"categoria": valor_invalido})

    assert respuesta.status_code == 422
    error = RespuestaError.model_validate(respuesta.json())
    assert error.error.codigo == "validacion_invalida"
    assert valor_invalido not in str(respuesta.json())


def test_get_frases_funciona_en_memoria_sin_modelos_cargados_ni_redis(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("MODELS_DIR", str(tmp_path / "volumen_inexistente"))
    monkeypatch.setenv("GEMINI_API_KEY", "")
    monkeypatch.setenv("REDIS_URL", "redis://127.0.0.1:1/0")

    class _DependenciaProhibida:
        def leer(self, _: str) -> bytes:
            raise AssertionError("GET /frases no debe consultar Redis")

        def transcribir(self, *_: object, **__: object) -> object:
            raise AssertionError("GET /frases no debe cargar ni invocar modelos")

        def cerrar(self) -> None:
            return None

    app.dependency_overrides[obtener_lector_audio] = _DependenciaProhibida
    app.dependency_overrides[obtener_transcriptor] = _DependenciaProhibida
    try:
        with TestClient(app) as cliente:
            resp_todas = cliente.get("/frases")
            assert resp_todas.status_code == 200
            assert RespuestaCatalogoFrases.model_validate(resp_todas.json()).total == 50

            resp_entrega = cliente.get("/frases", params={"categoria": "entrega_hablada"})
            assert resp_entrega.status_code == 200
            datos_entrega = RespuestaCatalogoFrases.model_validate(resp_entrega.json())
            assert datos_entrega.total == 10
    finally:
        app.dependency_overrides.clear()


def test_busqueda_manos_libres_acepta_variantes_habladas_y_protege_dosis_y_negaciones() -> None:
    coincidencia_cortesia = buscar_frase_plan_b(
        "Señora, por favor, ¿desde cuándo tiene el dolor y la fiebre?"
    )
    assert coincidencia_cortesia is not None
    assert coincidencia_cortesia.id == "anamnesis_dolor_fiebre_01"

    coincidencia_variante = buscar_frase_plan_b("hace cuánto tiene dolor y calentura")
    assert coincidencia_variante is not None
    assert coincidencia_variante.id == "anamnesis_dolor_fiebre_01"

    coincidencia_numero_letras = buscar_frase_plan_b(
        "Tome este medicamento cada ocho horas después de comer"
    )
    assert coincidencia_numero_letras is not None
    assert coincidencia_numero_letras.id == "entrega_hablada_cada_8h_comida_02"

    coincidencia_kichwa = buscar_frase_plan_b(
        "Haykapmantatak nanaytapash rupaytapash charinki",
        idioma_origen=IdiomaKinti.KICHWA,
    )
    assert coincidencia_kichwa is not None
    assert coincidencia_kichwa.id == "anamnesis_dolor_fiebre_01"

    # Candados clínicos: cambio de dosis, medicamento específico o inversión de negación.
    assert buscar_frase_plan_b("Tome este medicamento cada 4 horas después de comer.") is None
    assert buscar_frase_plan_b("Tome este medicamento cada cuatro horas después de comer.") is None
    assert buscar_frase_plan_b("Tome paracetamol de 500 mg cada 8 horas por 3 días.") is None
    assert buscar_frase_plan_b("Tome paracetamol cada 8 horas después de comer.") is None
    assert buscar_frase_plan_b("Coma grasas o picantes y alimentos suaves.") is None
    assert buscar_frase_plan_b("   ") is None
