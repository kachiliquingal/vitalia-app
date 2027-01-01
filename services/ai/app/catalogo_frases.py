"""Catálogo en memoria de frases clínicas Plan B y mini-glosario Kichwa (PF-58, ADR-0003)."""

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Annotated

from pydantic import Field

from app.contratos import (
    CategoriaFrasePlanB,
    EsquemaEstricto,
    FraseClinicaPlanB,
    IdiomaKinti,
    RespuestaCatalogoFrases,
)

DIRECTORIO_DATOS = Path(__file__).resolve().parent / "datos"
RUTA_FRASES_PLAN_B = DIRECTORIO_DATOS / "frases_plan_b.json"
RUTA_GLOSARIO_CLINICO = DIRECTORIO_DATOS / "glosario_clinico_kichwa.json"

_TABLA_TILDES = str.maketrans("áéíóúü", "aeiouu")
_PATRON_NO_ALFANUMERICO = re.compile(r"[^\w\s]", flags=re.UNICODE)
_PATRON_ESPACIOS = re.compile(r"\s+")
_PATRON_NUMEROS = re.compile(r"\b\d+(?:[.,]\d+)?\b")

_NUMEROS_EN_PALABRAS_ES: dict[str, str] = {
    "uno": "1",
    "una": "1",
    "dos": "2",
    "tres": "3",
    "cuatro": "4",
    "cinco": "5",
    "seis": "6",
    "siete": "7",
    "ocho": "8",
    "nueve": "9",
    "diez": "10",
    "once": "11",
    "doce": "12",
    "veinticuatro": "24",
}

# Se excluyen conectores y cortesías, conservando negaciones clínicas ("no", "sin", "ama", "mana").
_PALABRAS_VACIAS_ES: frozenset[str] = frozenset(
    {
        "a",
        "al",
        "con",
        "de",
        "del",
        "dona",
        "don",
        "el",
        "en",
        "es",
        "esta",
        "este",
        "favor",
        "ha",
        "la",
        "las",
        "le",
        "lo",
        "los",
        "me",
        "muy",
        "o",
        "para",
        "por",
        "que",
        "se",
        "senor",
        "senora",
        "su",
        "sus",
        "un",
        "usted",
        "y",
    }
)

_NEGACIONES_ES: frozenset[str] = frozenset({"no", "sin", "ni", "nunca", "evite"})
_NEGACIONES_KICHWA: frozenset[str] = frozenset({"ama", "mana", "manatak"})
_UMBRAL_COINCIDENCIA_TOKENS = 0.82


class ValidacionCatalogoPlanB(EsquemaEstricto):
    estado: str
    referencia_adr: str
    limitaciones_dialectales: str


class EntradaFrasePlanB(EsquemaEstricto):
    id: str
    categoria: CategoriaFrasePlanB
    texto_espanol: str
    texto_kichwa: str
    variantes_espanol: list[str] = Field(default_factory=list)

    def a_contrato(self) -> FraseClinicaPlanB:
        return FraseClinicaPlanB(
            id=self.id,
            categoria=self.categoria,
            texto_espanol=self.texto_espanol,
            texto_kichwa=self.texto_kichwa,
        )


class ArchivoCatalogoPlanB(EsquemaEstricto):
    version: str
    idioma_origen: IdiomaKinti
    idioma_destino: IdiomaKinti
    variante_kichwa: str
    validacion: ValidacionCatalogoPlanB
    frases: Annotated[list[EntradaFrasePlanB], Field(min_length=40, max_length=60)]


class TerminoGlosarioKichwa(EsquemaEstricto):
    categoria: str
    espanol: str
    kichwa: str


class EjemploFewShotKichwa(EsquemaEstricto):
    espanol: str
    kichwa: str


class GlosarioClinicoKichwa(EsquemaEstricto):
    version: str
    variante_kichwa: str
    reglas_ortograficas: Annotated[list[str], Field(min_length=1)]
    terminos: Annotated[list[TerminoGlosarioKichwa], Field(min_length=1)]
    ejemplos_few_shot: Annotated[list[EjemploFewShotKichwa], Field(min_length=1)]


@lru_cache(maxsize=1)
def cargar_archivo_catalogo(ruta: Path = RUTA_FRASES_PLAN_B) -> ArchivoCatalogoPlanB:
    """Carga y valida una sola vez en memoria RAM el banco cerrado de frases Plan B."""
    datos = json.loads(ruta.read_text(encoding="utf-8"))
    return ArchivoCatalogoPlanB.model_validate(datos)


@lru_cache(maxsize=1)
def obtener_glosario_clinico(ruta: Path = RUTA_GLOSARIO_CLINICO) -> GlosarioClinicoKichwa:
    """Carga y valida en memoria RAM el mini-glosario clínico reutilizado por PF-57."""
    datos = json.loads(ruta.read_text(encoding="utf-8"))
    return GlosarioClinicoKichwa.model_validate(datos)


def listar_frases_plan_b(
    categoria: CategoriaFrasePlanB | None = None,
) -> RespuestaCatalogoFrases:
    """Devuelve las frases del catálogo Plan B filtradas opcionalmente por categoría."""
    entradas = cargar_archivo_catalogo().frases
    if categoria is not None:
        entradas = [frase for frase in entradas if frase.categoria == categoria]
    frases = [frase.a_contrato() for frase in entradas]
    return RespuestaCatalogoFrases(total=len(frases), frases=frases)


def normalizar_texto_busqueda(
    texto: str,
    *,
    idioma: IdiomaKinti = IdiomaKinti.ESPANOL,
) -> str:
    """Normaliza minúsculas, tildes, puntuación y números básicos para búsqueda en memoria."""
    limpio = texto.strip().lower().translate(_TABLA_TILDES)
    limpio = _PATRON_NO_ALFANUMERICO.sub(" ", limpio)
    palabras = _PATRON_ESPACIOS.sub(" ", limpio).strip().split()
    if idioma == IdiomaKinti.ESPANOL:
        palabras = [_NUMEROS_EN_PALABRAS_ES.get(palabra, palabra) for palabra in palabras]
    return " ".join(palabras)


def _extraer_numeros(texto_normalizado: str) -> tuple[str, ...]:
    return tuple(_PATRON_NUMEROS.findall(texto_normalizado))


def _tiene_negacion(tokens: set[str], idioma: IdiomaKinti) -> bool:
    negaciones = _NEGACIONES_ES if idioma == IdiomaKinti.ESPANOL else _NEGACIONES_KICHWA
    return bool(tokens & negaciones)


def _tokens_significativos(texto_normalizado: str, idioma: IdiomaKinti) -> set[str]:
    palabras = set(texto_normalizado.split())
    if idioma == IdiomaKinti.ESPANOL:
        return palabras - _PALABRAS_VACIAS_ES
    return palabras


def buscar_frase_plan_b(
    texto: str,
    *,
    idioma_origen: IdiomaKinti = IdiomaKinti.ESPANOL,
) -> FraseClinicaPlanB | None:
    """Empareja en modo manos libres una frase hablada con el catálogo validado Plan B.

    Rechaza coincidencias débiles y cualquier discrepancia en números/posologías o negaciones
    para evitar alteraciones clínicas de dosis (ADR-0003).
    """
    consulta_norm = normalizar_texto_busqueda(texto, idioma=idioma_origen)
    if not consulta_norm:
        return None

    numeros_consulta = _extraer_numeros(consulta_norm)
    tokens_consulta = _tokens_significativos(consulta_norm, idioma_origen)
    if not tokens_consulta:
        return None
    negacion_consulta = _tiene_negacion(tokens_consulta, idioma_origen)

    mejor_frase: EntradaFrasePlanB | None = None
    mejor_puntaje = 0.0

    for entrada in cargar_archivo_catalogo().frases:
        candidatos = (
            (entrada.texto_espanol, *entrada.variantes_espanol)
            if idioma_origen == IdiomaKinti.ESPANOL
            else (entrada.texto_kichwa,)
        )

        for candidato in candidatos:
            candidato_norm = normalizar_texto_busqueda(candidato, idioma=idioma_origen)
            if _extraer_numeros(candidato_norm) != numeros_consulta:
                continue

            if candidato_norm == consulta_norm:
                return entrada.a_contrato()

            tokens_candidato = _tokens_significativos(candidato_norm, idioma_origen)
            if not tokens_candidato:
                continue
            if _tiene_negacion(tokens_candidato, idioma_origen) != negacion_consulta:
                continue

            union = tokens_consulta | tokens_candidato
            puntaje = len(tokens_consulta & tokens_candidato) / len(union)
            if puntaje >= _UMBRAL_COINCIDENCIA_TOKENS and puntaje > mejor_puntaje:
                mejor_puntaje = puntaje
                mejor_frase = entrada

    return mejor_frase.a_contrato() if mejor_frase is not None else None
