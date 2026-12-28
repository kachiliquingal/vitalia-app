"""Entidad raíz Paciente y reglas de dominio de Pacientes y Agenda."""

import math
from dataclasses import dataclass
from datetime import date, datetime
from decimal import ROUND_HALF_UP, Decimal
from enum import StrEnum

from app.compartido.errores import ReglaNegocioError
from app.compartido.ids import MedicoId, PacienteId
from app.compartido.validaciones import validar_cedula_ecuatoriana

DOS_DECIMALES = Decimal("0.01")
PESO_MAXIMO_KG = 500.0
TALLA_MINIMA_M = 0.30
TALLA_MAXIMA_M = 2.60


class SexoTipo(StrEnum):
    """Valores permitidos del enum public.sexo_tipo."""

    FEMENINO = "femenino"
    MASCULINO = "masculino"
    OTRO = "otro"


class IdiomaTipo(StrEnum):
    """Valores permitidos del enum public.idioma_tipo."""

    ESPANOL = "espanol"
    KICHWA = "kichwa"
    INGLES = "ingles"


def _validar_texto_obligatorio(valor: str, campo: str) -> str:
    if not isinstance(valor, str) or not valor.strip():
        raise ReglaNegocioError(
            f"El campo '{campo}' es obligatorio.",
            codigo=f"{campo}_invalido",
        )
    return valor.strip()


def _limpiar_texto_opcional(valor: str | None) -> str | None:
    if valor is None:
        return None
    limpio = valor.strip()
    return limpio or None


def _validar_decimal_positivo(
    valor: float | int | Decimal | None,
    *,
    campo: str,
    minimo: float = 0.0,
    maximo: float,
) -> float | None:
    if valor is None:
        return None
    if isinstance(valor, bool) or not isinstance(valor, (int, float, Decimal)):
        raise ReglaNegocioError(
            f"El campo '{campo}' debe ser numérico.",
            codigo=f"{campo}_invalido",
        )
    valor_float = float(valor)
    if not math.isfinite(valor_float):
        raise ReglaNegocioError(
            f"El campo '{campo}' debe ser un número finito.",
            codigo=f"{campo}_invalido",
        )
    redondeado = float(Decimal(str(valor)).quantize(DOS_DECIMALES, rounding=ROUND_HALF_UP))
    if not (minimo < redondeado < maximo):
        raise ReglaNegocioError(
            f"El campo '{campo}' debe ser mayor que {minimo} y menor que {maximo}.",
            codigo=f"{campo}_invalido",
        )
    return redondeado


def _validar_fecha_nacimiento(fecha: date) -> date:
    if isinstance(fecha, datetime) or not isinstance(fecha, date):
        raise ReglaNegocioError(
            "La fecha de nacimiento debe ser una fecha válida (YYYY-MM-DD).",
            codigo="fecha_nacimiento_invalida",
        )
    if fecha > date.today():
        raise ReglaNegocioError(
            "La fecha de nacimiento no puede ser futura.",
            codigo="fecha_nacimiento_invalida",
        )
    return fecha


def _validar_consentimiento(activo: bool, fecha: datetime | None) -> tuple[bool, datetime]:
    if not isinstance(activo, bool) or not activo:
        raise ReglaNegocioError(
            "El consentimiento de audio (LOPDP) es obligatorio para registrar al paciente.",
            codigo="consentimiento_audio_requerido",
        )
    if (
        not isinstance(fecha, datetime)
        or fecha.tzinfo is None
        or fecha.tzinfo.utcoffset(fecha) is None
    ):
        raise ReglaNegocioError(
            "La fecha del consentimiento de audio debe incluir zona horaria.",
            codigo="consentimiento_audio_invalido",
        )
    return True, fecha


@dataclass
class Paciente:
    """Agregado raíz que representa a un paciente atendido por un médico."""

    id: PacienteId
    medico_id: MedicoId
    nombres: str
    cedula: str
    fecha_nacimiento: date
    sexo: SexoTipo
    idioma: IdiomaTipo
    consentimiento_audio: bool
    consentimiento_audio_en: datetime | None
    numero_hc: str | None = None
    telefono_emergencia: str | None = None
    grupo_sanguineo: str | None = None
    peso_kg: float | None = None
    talla_m: float | None = None
    creado_en: datetime | None = None

    def __post_init__(self) -> None:
        self.nombres = _validar_texto_obligatorio(self.nombres, "nombres")
        self.cedula = validar_cedula_ecuatoriana(self.cedula)
        self.fecha_nacimiento = _validar_fecha_nacimiento(self.fecha_nacimiento)
        self.sexo = SexoTipo(self.sexo)
        self.idioma = IdiomaTipo(self.idioma)
        self.telefono_emergencia = _limpiar_texto_opcional(self.telefono_emergencia)
        self.grupo_sanguineo = _limpiar_texto_opcional(self.grupo_sanguineo)
        self.peso_kg = _validar_decimal_positivo(
            self.peso_kg, campo="peso_kg", maximo=PESO_MAXIMO_KG
        )
        self.talla_m = _validar_decimal_positivo(
            self.talla_m, campo="talla_m", minimo=TALLA_MINIMA_M, maximo=TALLA_MAXIMA_M
        )
        self.consentimiento_audio, self.consentimiento_audio_en = _validar_consentimiento(
            self.consentimiento_audio, self.consentimiento_audio_en
        )

    @property
    def edad_anios(self) -> int:
        """Calcula la edad actual del paciente en años cumplidos."""
        hoy = date.today()
        cumplio = (hoy.month, hoy.day) >= (
            self.fecha_nacimiento.month,
            self.fecha_nacimiento.day,
        )
        return hoy.year - self.fecha_nacimiento.year - (0 if cumplio else 1)

    @classmethod
    def reconstruir(
        cls,
        *,
        id: PacienteId,
        medico_id: MedicoId,
        numero_hc: str,
        nombres: str,
        cedula: str,
        fecha_nacimiento: date,
        sexo: SexoTipo,
        idioma: IdiomaTipo,
        consentimiento_audio: bool,
        consentimiento_audio_en: datetime | None,
        telefono_emergencia: str | None = None,
        grupo_sanguineo: str | None = None,
        peso_kg: float | None = None,
        talla_m: float | None = None,
        creado_en: datetime | None = None,
    ) -> "Paciente":
        """Reconstruye un Paciente desde BD sin bloquear lecturas por datos legados."""
        paciente = cls.__new__(cls)
        paciente.id = id
        paciente.medico_id = medico_id
        paciente.numero_hc = numero_hc
        paciente.nombres = nombres
        paciente.cedula = cedula
        paciente.fecha_nacimiento = fecha_nacimiento
        paciente.sexo = SexoTipo(sexo)
        paciente.idioma = IdiomaTipo(idioma)
        paciente.telefono_emergencia = telefono_emergencia
        paciente.grupo_sanguineo = grupo_sanguineo
        paciente.peso_kg = float(peso_kg) if peso_kg is not None else None
        paciente.talla_m = float(talla_m) if talla_m is not None else None
        paciente.consentimiento_audio = consentimiento_audio
        paciente.consentimiento_audio_en = consentimiento_audio_en
        paciente.creado_en = creado_en
        return paciente

    def actualizar_datos(
        self,
        *,
        nombres: str,
        cedula: str,
        fecha_nacimiento: date,
        sexo: SexoTipo,
        idioma: IdiomaTipo,
        telefono_emergencia: str | None,
        grupo_sanguineo: str | None,
        peso_kg: float | None,
        talla_m: float | None,
    ) -> None:
        """Actualiza los datos editables del paciente conservando numero_hc y consentimiento."""
        nuevos_nombres = _validar_texto_obligatorio(nombres, "nombres")
        nueva_cedula = validar_cedula_ecuatoriana(cedula)
        nueva_fecha = _validar_fecha_nacimiento(fecha_nacimiento)
        nuevo_sexo = SexoTipo(sexo)
        nuevo_idioma = IdiomaTipo(idioma)
        nuevo_peso = _validar_decimal_positivo(peso_kg, campo="peso_kg", maximo=PESO_MAXIMO_KG)
        nueva_talla = _validar_decimal_positivo(talla_m, campo="talla_m", minimo=TALLA_MINIMA_M, maximo=TALLA_MAXIMA_M)

        self.nombres = nuevos_nombres
        self.cedula = nueva_cedula
        self.fecha_nacimiento = nueva_fecha
        self.sexo = nuevo_sexo
        self.idioma = nuevo_idioma
        self.telefono_emergencia = _limpiar_texto_opcional(telefono_emergencia)
        self.grupo_sanguineo = _limpiar_texto_opcional(grupo_sanguineo)
        self.peso_kg = nuevo_peso
        self.talla_m = _validar_decimal_positivo(
            self.talla_m, campo="talla_m", minimo=TALLA_MINIMA_M, maximo=TALLA_MAXIMA_M
        )
