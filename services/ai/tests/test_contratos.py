import math
from pathlib import Path
from typing import Any

import pytest
import yaml
from pydantic import BaseModel, ValidationError

from app.contratos import (
    PeticionResumen,
    PeticionTraducir,
    PeticionTranscribir,
    PeticionVoz,
    RespuestaBorradorResumen,
    RespuestaCatalogoFrases,
    RespuestaError,
    RespuestaSalud,
    RespuestaTraducir,
    RespuestaTranscribir,
    RespuestaVoz,
    SignosVitalesContexto,
    TurnoEntradaResumen,
)

RUTA_OPENAPI = Path(__file__).resolve().parents[3] / "packages" / "contracts" / "ai-openapi.yaml"


def _cargar_openapi() -> dict[str, Any]:
    return yaml.safe_load(RUTA_OPENAPI.read_text(encoding="utf-8"))


def _extraer_ejemplos_json(contenido_json: dict[str, Any]) -> list[dict[str, Any]]:
    if "example" in contenido_json:
        return [contenido_json["example"]]
    if "examples" in contenido_json:
        return [item["value"] for item in contenido_json["examples"].values()]
    return []


def test_openapi_define_endpoints_con_ejemplos_peticion_respuesta_y_error() -> None:
    especificacion = _cargar_openapi()
    assert especificacion["openapi"] == "3.1.0"

    rutas_esperadas = (
        ("/health", "get"),
        ("/transcribir", "post"),
        ("/traducir", "post"),
        ("/frases", "get"),
        ("/voz", "post"),
        ("/resumen", "post"),
    )

    rutas = especificacion["paths"]
    for ruta, metodo in rutas_esperadas:
        assert ruta in rutas
        operacion = rutas[ruta][metodo]

        if metodo == "post":
            media_peticion = operacion["requestBody"]["content"]["application/json"]
            assert _extraer_ejemplos_json(media_peticion)

        respuestas = operacion["responses"]
        media_exito = respuestas["200"]["content"]["application/json"]
        assert _extraer_ejemplos_json(media_exito)

        codigos_error = [codigo for codigo in respuestas if codigo != "200"]
        assert codigos_error
        for codigo in codigos_error:
            media_error = respuestas[codigo]["content"]["application/json"]
            ejemplos_error = _extraer_ejemplos_json(media_error)
            assert ejemplos_error
            for ejemplo in ejemplos_error:
                RespuestaError.model_validate(ejemplo)


def test_ejemplos_openapi_sincronizados_con_esquemas_pydantic() -> None:
    rutas = _cargar_openapi()["paths"]
    mapa_validacion: tuple[
        tuple[str, str, type[BaseModel] | None, type[BaseModel]],
        ...,
    ] = (
        ("/health", "get", None, RespuestaSalud),
        ("/transcribir", "post", PeticionTranscribir, RespuestaTranscribir),
        ("/traducir", "post", PeticionTraducir, RespuestaTraducir),
        ("/frases", "get", None, RespuestaCatalogoFrases),
        ("/voz", "post", PeticionVoz, RespuestaVoz),
        ("/resumen", "post", PeticionResumen, RespuestaBorradorResumen),
    )

    for ruta, metodo, modelo_peticion, modelo_respuesta in mapa_validacion:
        operacion = rutas[ruta][metodo]
        if modelo_peticion is not None:
            media_peticion = operacion["requestBody"]["content"]["application/json"]
            for ejemplo in _extraer_ejemplos_json(media_peticion):
                modelo_peticion.model_validate(ejemplo)

        media_respuesta = operacion["responses"]["200"]["content"]["application/json"]
        for ejemplo in _extraer_ejemplos_json(media_respuesta):
            modelo_respuesta.model_validate(ejemplo)


def test_referencia_audio_temporal_exige_formato_redis_sin_datos_personales() -> None:
    peticion_turno = PeticionTranscribir(
        audio_ref=(
            "audio:turno:7c9e6679-7425-40de-944b-e07fc1f90ae7:3fa85f64-5717-4562-b3fc-2c963f66afa6"
        ),
    )
    assert peticion_turno.contexto == "turno"

    for referencia_invalida in (
        "audio:paciente:maria-quishpe:1712345678",
        "grabacion_consulta.wav",
        "audio:turno:123:456",
    ):
        with pytest.raises(ValidationError):
            PeticionTranscribir(audio_ref=referencia_invalida)


def test_peticion_transcribir_exige_consistencia_entre_prefijo_y_contexto() -> None:
    ref_turno = (
        "audio:turno:7c9e6679-7425-40de-944b-e07fc1f90ae7:3fa85f64-5717-4562-b3fc-2c963f66afa6"
    )
    ref_dictado = (
        "audio:dictado:9b1deb4d-3b7d-4bad-9bdd-2b0d7b3dcb6d:1b9d6bcd-bbfd-4b2d-9b5d-ab8dfbbd4bed"
    )

    peticion_dictado = PeticionTranscribir(audio_ref=ref_dictado, contexto="dictado")
    assert peticion_dictado.contexto == "dictado"

    with pytest.raises(ValidationError):
        PeticionTranscribir(audio_ref=ref_dictado, contexto="turno")

    with pytest.raises(ValidationError):
        PeticionTranscribir(audio_ref=ref_turno, contexto="dictado")


def test_esquemas_rechazan_nan_infinito_y_booleanos_en_campos_numericos() -> None:
    signos_validos = SignosVitalesContexto.model_validate({"temperatura_c": 37, "peso_kg": 68.5})
    assert signos_validos.temperatura_c == 37.0

    for valor_invalido in (math.nan, math.inf, -math.inf, True, False):
        with pytest.raises(ValidationError):
            SignosVitalesContexto.model_validate({"temperatura_c": valor_invalido})

    with pytest.raises(ValidationError):
        SignosVitalesContexto.model_validate({"spo2_pct": True})

    with pytest.raises(ValidationError):
        TurnoEntradaResumen.model_validate(
            {
                "orden": True,
                "hablante": "medico",
                "idioma": "espanol",
                "texto": "Control general",
            }
        )


def test_reglas_adr0003_voz_solo_kichwa_y_traduccion_idiomas_distintos() -> None:
    with pytest.raises(ValidationError):
        PeticionVoz.model_validate({"texto": "Tome agua abundante", "idioma": "espanol"})

    with pytest.raises(ValidationError):
        PeticionTraducir.model_validate(
            {
                "texto": "Allillachu",
                "idioma_origen": "kichwa",
                "idioma_destino": "kichwa",
            }
        )


def test_borrador_resumen_exige_banderas_de_control_medico_y_lopdp() -> None:
    with pytest.raises(ValidationError):
        PeticionResumen.model_validate({"turnos": [], "idioma_entrega": "espanol"})

    base_resumen = {
        "es_borrador": True,
        "texto_anonimizado": True,
        "motivo_sintomas": "Cefalea",
        "diagnostico_sugerido": None,
        "diagnostico_cie10_sugerido": None,
        "indicaciones": "Reposo",
        "receta_borrador": [],
        "idioma_entrega": "espanol",
        "entrega_texto": "Guarde reposo.",
        "modelo": "gemini-3.5-flash-lite",
    }

    with pytest.raises(ValidationError):
        RespuestaBorradorResumen.model_validate({**base_resumen, "es_borrador": False})

    with pytest.raises(ValidationError):
        RespuestaBorradorResumen.model_validate({**base_resumen, "texto_anonimizado": False})
