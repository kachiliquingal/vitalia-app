"""Entidad raíz Medico y reglas de dominio del contexto Cuenta y Plan."""

import re
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum

from app.compartido.errores import ReglaNegocioError
from app.compartido.ids import MedicoId
from app.compartido.validaciones import validar_cedula_ecuatoriana

PAUSAS_SILENCIO_VALIDAS = (2, 3, 5)
PATRON_REGISTRO_MSP = re.compile(r"^[A-Za-z0-9][A-Za-z0-9\-]{2,49}$")


class PlanTipo(StrEnum):
    """Planes disponibles en VITALIA+."""

    ESENCIAL = "esencial"
    ILIMITADO = "ilimitado"
    PRO = "pro"


def validar_pausa_silencio(segundos: int) -> int:
    """Valida que la pausa de silencio sea exactamente 2, 3 o 5 segundos."""
    if isinstance(segundos, bool) or not isinstance(segundos, int):
        raise ReglaNegocioError(
            "La pausa de silencio debe ser un número entero (2, 3 o 5 segundos).",
            codigo="pausa_silencio_invalida",
        )
    if segundos not in PAUSAS_SILENCIO_VALIDAS:
        raise ReglaNegocioError(
            "La pausa de silencio solo permite 2, 3 o 5 segundos.",
            codigo="pausa_silencio_invalida",
        )
    return segundos


def validar_registro_msp(registro_msp: str) -> str:
    """Valida y normaliza el código de registro profesional del MSP."""
    if not isinstance(registro_msp, str):
        raise ReglaNegocioError(
            "El registro MSP debe ser texto.",
            codigo="registro_msp_invalido",
        )
    limpio = registro_msp.strip().upper()
    if not PATRON_REGISTRO_MSP.match(limpio):
        raise ReglaNegocioError(
            "El registro MSP debe tener entre 3 y 50 caracteres alfanuméricos o guiones.",
            codigo="registro_msp_invalido",
        )
    return limpio


def _validar_texto_obligatorio(valor: str, campo: str) -> str:
    if not isinstance(valor, str) or not valor.strip():
        raise ReglaNegocioError(
            f"El campo '{campo}' es obligatorio.",
            codigo=f"{campo}_invalido",
        )
    return valor.strip()


@dataclass
class Medico:
    """Agregado raíz que representa el perfil profesional del médico."""

    id: MedicoId
    nombres: str
    cedula: str
    registro_msp: str
    especialidad: str
    centro_salud: str
    plan: PlanTipo = PlanTipo.ESENCIAL
    plan_vence_en: datetime | None = None
    pausa_silencio_seg: int = 3
    onboarding_completo: bool = False
    creado_en: datetime | None = None

    def __post_init__(self) -> None:
        self.nombres = _validar_texto_obligatorio(self.nombres, "nombres")
        self.cedula = validar_cedula_ecuatoriana(self.cedula)
        self.registro_msp = validar_registro_msp(self.registro_msp)
        self.especialidad = _validar_texto_obligatorio(self.especialidad, "especialidad")
        self.centro_salud = _validar_texto_obligatorio(self.centro_salud, "centro_salud")
        self.pausa_silencio_seg = validar_pausa_silencio(self.pausa_silencio_seg)
        self.plan = PlanTipo(self.plan)
        if not isinstance(self.onboarding_completo, bool):
            raise ReglaNegocioError(
                "El campo 'onboarding_completo' debe ser booleano.",
                codigo="onboarding_invalido",
            )

    @classmethod
    def reconstruir(
        cls,
        *,
        id: MedicoId,
        nombres: str,
        cedula: str,
        registro_msp: str,
        especialidad: str,
        centro_salud: str,
        plan: PlanTipo = PlanTipo.ESENCIAL,
        plan_vence_en: datetime | None = None,
        pausa_silencio_seg: int = 3,
        onboarding_completo: bool = False,
        creado_en: datetime | None = None,
    ) -> "Medico":
        """Reconstruye un Medico persistido en BD sin re-ejecutar validaciones de alta."""
        medico = cls.__new__(cls)
        medico.id = id
        medico.nombres = nombres
        medico.cedula = cedula
        medico.registro_msp = registro_msp
        medico.especialidad = especialidad
        medico.centro_salud = centro_salud
        medico.plan = PlanTipo(plan)
        medico.plan_vence_en = plan_vence_en
        medico.pausa_silencio_seg = pausa_silencio_seg
        medico.onboarding_completo = onboarding_completo
        medico.creado_en = creado_en
        return medico

    def actualizar_perfil(
        self,
        *,
        nombres: str,
        cedula: str,
        registro_msp: str,
        especialidad: str,
        centro_salud: str,
        pausa_silencio_seg: int,
        onboarding_completo: bool,
    ) -> None:
        """Actualiza los campos editables del perfil sin alterar el plan."""
        nuevos_nombres = _validar_texto_obligatorio(nombres, "nombres")
        nueva_cedula = validar_cedula_ecuatoriana(cedula)
        nuevo_registro_msp = validar_registro_msp(registro_msp)
        nueva_especialidad = _validar_texto_obligatorio(especialidad, "especialidad")
        nuevo_centro = _validar_texto_obligatorio(centro_salud, "centro_salud")
        nueva_pausa = validar_pausa_silencio(pausa_silencio_seg)
        if not isinstance(onboarding_completo, bool):
            raise ReglaNegocioError(
                "El campo 'onboarding_completo' debe ser booleano.",
                codigo="onboarding_invalido",
            )

        self.nombres = nuevos_nombres
        self.cedula = nueva_cedula
        self.registro_msp = nuevo_registro_msp
        self.especialidad = nueva_especialidad
        self.centro_salud = nuevo_centro
        self.pausa_silencio_seg = nueva_pausa
        self.onboarding_completo = onboarding_completo
