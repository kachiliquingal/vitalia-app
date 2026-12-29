from enum import StrEnum
from typing import Annotated, Any, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, StrictFloat, StrictInt, model_validator

# Formato en Redis: audio:{turno|dictado}:{origen_id}:{fragmento_id} sin datos personales.
PATRON_AUDIO_TEMPORAL_REF = r"^audio:(turno|dictado):[0-9a-fA-F-]{36}:[0-9a-fA-F-]{36}$"


class IdiomaKinti(StrEnum):
    ESPANOL = "espanol"
    KICHWA = "kichwa"


class IdiomaVozKinti(StrEnum):
    KICHWA = "kichwa"


class FormatoAudioTemporal(StrEnum):
    WAV = "wav"
    M4A = "m4a"
    WEBM = "webm"


class ContextoTranscripcion(StrEnum):
    TURNO = "turno"
    DICTADO = "dictado"


class HablanteTurno(StrEnum):
    MEDICO = "medico"
    PACIENTE = "paciente"
    KINTI = "kinti"


class OrigenTraduccion(StrEnum):
    CATALOGO_PLAN_B = "catalogo_plan_b"
    GEMINI_GLOSARIO = "gemini_glosario"


class CategoriaFrasePlanB(StrEnum):
    SALUDO = "saludo"
    ANAMNESIS = "anamnesis"
    EXAMEN_FISICO = "examen_fisico"
    INDICACIONES = "indicaciones"
    ENTREGA_HABLADA = "entrega_hablada"


class EsquemaEstricto(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)


class RespuestaSalud(EsquemaEstricto):
    estado: Literal["ok"] = "ok"
    servicio: Literal["ai"] = "ai"


class IdentificadoresPaciente(EsquemaEstricto):
    nombres: str | None = None
    cedula: str | None = None
    telefono: str | None = None


class PeticionTranscribir(EsquemaEstricto):
    audio_ref: Annotated[str, Field(pattern=PATRON_AUDIO_TEMPORAL_REF)]
    formato_audio: FormatoAudioTemporal = FormatoAudioTemporal.WAV
    idioma: IdiomaKinti = IdiomaKinti.ESPANOL
    contexto: ContextoTranscripcion = ContextoTranscripcion.TURNO

    @model_validator(mode="after")
    def validar_contexto_audio_ref(self) -> Self:
        prefijo_esperado = f"audio:{self.contexto.value}:"
        if not self.audio_ref.startswith(prefijo_esperado):
            msg = "El prefijo de audio_ref debe coincidir con el contexto indicado."
            raise ValueError(msg)
        return self


class RespuestaTranscribir(EsquemaEstricto):
    texto: str
    idioma: IdiomaKinti
    duracion_ms: Annotated[StrictInt, Field(ge=0)]
    modelo: str


class PeticionTraducir(EsquemaEstricto):
    texto: Annotated[str, Field(min_length=1, max_length=2000)]
    idioma_origen: IdiomaKinti
    idioma_destino: IdiomaKinti
    solo_catalogo: bool = False
    identificadores_paciente: IdentificadoresPaciente | None = None

    @model_validator(mode="after")
    def validar_idiomas_distintos(self) -> Self:
        if self.idioma_origen == self.idioma_destino:
            msg = "El idioma_origen y el idioma_destino deben ser distintos."
            raise ValueError(msg)
        return self


class RespuestaTraducir(EsquemaEstricto):
    texto_traducido: str
    idioma_origen: IdiomaKinti
    idioma_destino: IdiomaKinti
    origen_traduccion: OrigenTraduccion
    frase_id: str | None = None
    texto_anonimizado: bool


class FraseClinicaPlanB(EsquemaEstricto):
    id: str
    categoria: CategoriaFrasePlanB
    texto_espanol: str
    texto_kichwa: str


class RespuestaCatalogoFrases(EsquemaEstricto):
    total: Annotated[StrictInt, Field(ge=0)]
    frases: list[FraseClinicaPlanB]


class PeticionVoz(EsquemaEstricto):
    texto: Annotated[str, Field(min_length=1, max_length=1000)]
    idioma: IdiomaVozKinti


class RespuestaVoz(EsquemaEstricto):
    audio_base64: str
    formato_audio: Literal["wav"] = "wav"
    frecuencia_hz: Literal[16000] = 16000
    duracion_ms: Annotated[StrictInt, Field(ge=0)]
    idioma: IdiomaVozKinti = IdiomaVozKinti.KICHWA
    texto_normalizado: str
    modelo: str


class TurnoEntradaResumen(EsquemaEstricto):
    orden: Annotated[StrictInt, Field(ge=1)]
    hablante: HablanteTurno
    idioma: IdiomaKinti
    texto: Annotated[str, Field(min_length=1)]


class SignosVitalesContexto(EsquemaEstricto):
    temperatura_c: StrictFloat | None = None
    spo2_pct: StrictInt | None = None
    sistolica_mmhg: StrictInt | None = None
    diastolica_mmhg: StrictInt | None = None
    frecuencia_cardiaca_lpm: StrictInt | None = None
    peso_kg: StrictFloat | None = None


class PeticionResumen(EsquemaEstricto):
    turnos: Annotated[list[TurnoEntradaResumen], Field(min_length=1)]
    idioma_entrega: IdiomaKinti = IdiomaKinti.ESPANOL
    signos_vitales: SignosVitalesContexto | None = None
    identificadores_paciente: IdentificadoresPaciente | None = None


class ItemRecetaBorrador(EsquemaEstricto):
    medicamento: str
    concentracion: str | None = None
    via: str | None = None
    frecuencia: str
    duracion: str
    indicacion: str | None = None


class RespuestaBorradorResumen(EsquemaEstricto):
    es_borrador: Literal[True] = True
    texto_anonimizado: Literal[True] = True
    motivo_sintomas: str | None = None
    diagnostico_sugerido: str | None = None
    diagnostico_cie10_sugerido: str | None = None
    indicaciones: str | None = None
    receta_borrador: list[ItemRecetaBorrador]
    idioma_entrega: IdiomaKinti
    entrega_texto: str
    modelo: str


class DetalleError(EsquemaEstricto):
    codigo: str
    mensaje: str
    detalle: dict[str, Any] | list[Any] | str | None = None


class RespuestaError(EsquemaEstricto):
    error: DetalleError
