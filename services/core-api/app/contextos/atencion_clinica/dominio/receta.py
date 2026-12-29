"""Entidad LineaReceta y servicio de dominio para cruce contra alergias activas."""

import re
import unicodedata
from collections.abc import Iterable
from datetime import datetime
from uuid import UUID

from app.compartido.errores import ErrorAplicacion, ReglaNegocioError
from app.compartido.ids import ConsultaId, MedicoId, nuevo_uuid

FAMILIAS_FARMACOLOGICAS: dict[str, frozenset[str]] = {
    "penicilina": frozenset(
        {
            "penicilina",
            "penicilinas",
            "amoxicilina",
            "ampicilina",
            "dicloxacilina",
            "cloxacilina",
            "oxacilina",
            "piperacilina",
        }
    ),
    "aines": frozenset(
        {
            "aine",
            "aines",
            "ibuprofeno",
            "naproxeno",
            "diclofenaco",
            "ketorolaco",
            "meloxicam",
            "aspirina",
            "acido acetilsalicilico",
        }
    ),
    "sulfonamidas": frozenset(
        {
            "sulfa",
            "sulfas",
            "sulfonamida",
            "sulfonamidas",
            "sulfametoxazol",
            "trimetoprim",
            "cotrimoxazol",
            "sulfadiazina",
        }
    ),
    "cefalosporinas": frozenset(
        {
            "cefalosporina",
            "cefalosporinas",
            "cefalexina",
            "ceftriaxona",
            "cefuroxima",
            "cefixima",
            "cefadroxilo",
        }
    ),
    "macrolidos": frozenset(
        {
            "macrolido",
            "macrolidos",
            "azitromicina",
            "claritromicina",
            "eritromicina",
        }
    ),
}


class MedicoNoAutorizadoRecetaError(ErrorAplicacion):
    """Se lanza cuando otro médico intenta modificar una línea de receta ajena."""

    def __init__(self) -> None:
        super().__init__(
            mensaje="No tiene permisos para modificar esta receta.",
            codigo="medico_no_autorizado",
            status_code=403,
        )


def _normalizar_texto(texto: str) -> str:
    sin_tildes = "".join(
        c for c in unicodedata.normalize("NFKD", texto) if not unicodedata.combining(c)
    )
    limpio = re.sub(r"[^a-z0-9\s]+", " ", sin_tildes.lower())
    return " ".join(limpio.split())


def _familias_de_termino(texto_normalizado: str) -> set[str]:
    palabras = set(texto_normalizado.split())
    familias: set[str] = set()
    for nombre_familia, miembros in FAMILIAS_FARMACOLOGICAS.items():
        if any(m in palabras or (len(m.split()) > 1 and m in texto_normalizado) for m in miembros):
            familias.add(nombre_familia)
    return familias


def detectar_alergias_coincidentes(
    medicamento: str,
    alergias_activas: Iterable[str],
) -> tuple[str, ...]:
    """Contrasta un medicamento contra las alergias activas del paciente."""
    med_norm = _normalizar_texto(medicamento)
    if not med_norm:
        return ()

    med_palabras = set(med_norm.split())
    med_familias = _familias_de_termino(med_norm)
    coincidencias: list[str] = []

    for alergia in alergias_activas:
        if not isinstance(alergia, str) or not alergia.strip():
            continue
        al_norm = _normalizar_texto(alergia)
        if not al_norm:
            continue

        al_palabras = set(al_norm.split())
        coincide_directo = (
            al_norm in med_norm
            or med_norm in al_norm
            or bool(med_palabras & al_palabras)
        )
        coincide_familia = bool(med_familias & _familias_de_termino(al_norm))

        if coincide_directo or coincide_familia:
            coincidencias.append(alergia.strip())

    return tuple(coincidencias)


def _exigir_texto(valor: str, campo: str) -> str:
    if not isinstance(valor, str) or not valor.strip():
        raise ReglaNegocioError(
            f"El campo '{campo}' de la receta es obligatorio.",
            codigo=f"{campo}_invalido",
        )
    return valor.strip()


def _limpiar_opcional(valor: str | None) -> str | None:
    if valor is None:
        return None
    limpio = valor.strip()
    return limpio or None


class LineaReceta:
    """Línea individual de tratamiento vinculada a un ResumenClinico."""

    def __init__(
        self,
        *,
        id: UUID,
        consulta_id: ConsultaId,
        medico_id: MedicoId,
        medicamento: str,
        frecuencia: str,
        duracion: str,
        concentracion: str | None = None,
        via: str | None = None,
        indicacion: str | None = None,
        alerta_alergia: bool = False,
        alerta_aceptada_por_medico: bool = False,
        creado_en: datetime | None = None,
    ) -> None:
        self._id = id
        self._consulta_id = consulta_id
        self._medico_id = medico_id
        self._medicamento = _exigir_texto(medicamento, "medicamento")
        self._frecuencia = _exigir_texto(frecuencia, "frecuencia")
        self._duracion = _exigir_texto(duracion, "duracion")
        self._concentracion = _limpiar_opcional(concentracion)
        self._via = _limpiar_opcional(via)
        self._indicacion = _limpiar_opcional(indicacion)
        if not isinstance(alerta_alergia, bool) or not isinstance(
            alerta_aceptada_por_medico, bool
        ):
            raise ReglaNegocioError(
                "Las banderas de alerta de alergia deben ser booleanas.",
                codigo="alerta_alergia_invalida",
            )
        self._alerta_alergia = alerta_alergia
        self._alerta_aceptada_por_medico = alerta_aceptada_por_medico if alerta_alergia else False
        self._creado_en = creado_en

    @classmethod
    def crear(
        cls,
        *,
        consulta_id: ConsultaId,
        medico_id: MedicoId,
        medicamento: str,
        frecuencia: str,
        duracion: str,
        alergias_activas: Iterable[str] = (),
        concentracion: str | None = None,
        via: str | None = None,
        indicacion: str | None = None,
    ) -> "LineaReceta":
        """Crea una línea de receta evaluando automáticamente el cruce con alergias."""
        coincidencias = detectar_alergias_coincidentes(medicamento, alergias_activas)
        return cls(
            id=nuevo_uuid(),
            consulta_id=consulta_id,
            medico_id=medico_id,
            medicamento=medicamento,
            frecuencia=frecuencia,
            duracion=duracion,
            concentracion=concentracion,
            via=via,
            indicacion=indicacion,
            alerta_alergia=bool(coincidencias),
            alerta_aceptada_por_medico=False,
        )

    @classmethod
    def reconstruir(
        cls,
        *,
        id: UUID,
        consulta_id: ConsultaId,
        medico_id: MedicoId,
        medicamento: str,
        frecuencia: str,
        duracion: str,
        concentracion: str | None,
        via: str | None,
        indicacion: str | None,
        alerta_alergia: bool,
        alerta_aceptada_por_medico: bool,
        creado_en: datetime | None = None,
    ) -> "LineaReceta":
        """Reconstruye una línea de receta desde BD sin re-evaluar alertas."""
        linea = cls.__new__(cls)
        linea._id = id
        linea._consulta_id = consulta_id
        linea._medico_id = medico_id
        linea._medicamento = medicamento
        linea._frecuencia = frecuencia
        linea._duracion = duracion
        linea._concentracion = concentracion
        linea._via = via
        linea._indicacion = indicacion
        linea._alerta_alergia = alerta_alergia
        linea._alerta_aceptada_por_medico = alerta_aceptada_por_medico
        linea._creado_en = creado_en
        return linea

    @property
    def id(self) -> UUID:
        return self._id

    @property
    def consulta_id(self) -> ConsultaId:
        return self._consulta_id

    @property
    def medico_id(self) -> MedicoId:
        return self._medico_id

    @property
    def medicamento(self) -> str:
        return self._medicamento

    @property
    def concentracion(self) -> str | None:
        return self._concentracion

    @property
    def via(self) -> str | None:
        return self._via

    @property
    def frecuencia(self) -> str:
        return self._frecuencia

    @property
    def duracion(self) -> str:
        return self._duracion

    @property
    def indicacion(self) -> str | None:
        return self._indicacion

    @property
    def alerta_alergia(self) -> bool:
        return self._alerta_alergia

    @property
    def alerta_aceptada_por_medico(self) -> bool:
        return self._alerta_aceptada_por_medico

    @property
    def creado_en(self) -> datetime | None:
        return self._creado_en

    @property
    def requiere_confirmacion_alergia(self) -> bool:
        """True si existe una alerta activa que el médico aún no ha aceptado."""
        return self._alerta_alergia and not self._alerta_aceptada_por_medico

    def aceptar_alerta_alergia(self, medico_id: MedicoId) -> None:
        """Registra la confirmación explícita del médico ante una alerta de alergia."""
        if medico_id != self._medico_id:
            raise MedicoNoAutorizadoRecetaError()
        if not self._alerta_alergia:
            raise ReglaNegocioError(
                "Esta línea de receta no tiene una alerta de alergia activa.",
                codigo="sin_alerta_alergia",
            )
        self._alerta_aceptada_por_medico = True
