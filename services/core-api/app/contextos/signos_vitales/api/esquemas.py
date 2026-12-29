"""Esquemas Pydantic alineados 1:1 con packages/contracts/openapi.yaml (PF-93)."""

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, StrictFloat, StrictInt

from app.contextos.signos_vitales.dominio.lectura import Origen
from app.contextos.signos_vitales.dominio.registro import RegistroSignosVitales


class LecturaSignosVitalesRequest(BaseModel):
    """Payload de entrada de POST /consultas/{consulta_id}/signos (PF-93)."""

    model_config = ConfigDict(extra="forbid")

    medida_en: datetime
    origen: Origen
    temperatura_c: StrictFloat | StrictInt | None = None
    spo2_pct: StrictInt | None = None
    sistolica_mmhg: StrictInt | None = None
    diastolica_mmhg: StrictInt | None = None
    frecuencia_cardiaca_lpm: StrictInt | None = None
    peso_kg: StrictFloat | StrictInt | None = None
    escenario: str | None = None
    equipos: list[dict[str, Any]] | None = None


class AlertaSignosResponse(BaseModel):
    """Alerta clínica calculada por evaluar_alertas (PF-40)."""

    codigo: str
    severidad: str
    mensaje: str


class LecturaSignosRegistradaResponse(BaseModel):
    """Lectura persistida en public.signos_vitales con alertas recalculadas."""

    id: UUID
    consulta_id: UUID
    medida_en: datetime
    origen: str
    temperatura_c: float | None
    spo2_pct: int | None
    sistolica_mmhg: int | None
    diastolica_mmhg: int | None
    frecuencia_cardiaca_lpm: int | None
    peso_kg: float | None
    alertas: list[AlertaSignosResponse]
    validada_en: datetime | None

    @classmethod
    def desde_dominio(cls, registro: RegistroSignosVitales) -> "LecturaSignosRegistradaResponse":
        lectura = registro.lectura
        return cls(
            id=registro.id,
            consulta_id=registro.consulta_id,
            medida_en=lectura.medida_en,
            origen=lectura.origen.value,
            temperatura_c=lectura.temperatura_c,
            spo2_pct=lectura.spo2_pct,
            sistolica_mmhg=lectura.presion.sistolica_mmhg if lectura.presion else None,
            diastolica_mmhg=lectura.presion.diastolica_mmhg if lectura.presion else None,
            frecuencia_cardiaca_lpm=lectura.frecuencia_cardiaca_lpm,
            peso_kg=lectura.peso_kg,
            alertas=[
                AlertaSignosResponse(
                    codigo=alerta.tipo.value,
                    severidad=alerta.severidad.value,
                    mensaje=alerta.mensaje,
                )
                for alerta in registro.alertas
            ],
            validada_en=registro.validada_en,
        )


class ResultadoValidacionSignosResponse(BaseModel):
    """Respuesta de POST /consultas/{consulta_id}/signos/validar."""

    validadas: int
    lecturas: list[LecturaSignosRegistradaResponse]
