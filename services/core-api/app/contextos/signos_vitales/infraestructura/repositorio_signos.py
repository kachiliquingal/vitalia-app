"""Repositorio SQLAlchemy de Signos Vitales y validador de consulta sin acoplar contextos."""

from sqlalchemy import select, text, update
from sqlalchemy.orm import Session

from app.compartido.errores import ErrorAplicacion, NoEncontradoError
from app.compartido.ids import ConsultaId, MedicoId
from app.contextos.signos_vitales.dominio.alertas import evaluar_alertas
from app.contextos.signos_vitales.dominio.lectura import Lectura, Origen, PresionArterial
from app.contextos.signos_vitales.dominio.registro import RegistroSignosVitales
from app.contextos.signos_vitales.infraestructura.modelos import SignoVitalORM

ESTADOS_ACTIVOS_SIGNOS = frozenset({"en_curso", "en_dialogo"})

SQL_CONSULTA_ESTADO = text(
    """
    SELECT estado::text AS estado
    FROM public.consultas
    WHERE id = :consulta_id
      AND medico_id = :medico_id
    """
)


def _a_dominio(modelo: SignoVitalORM) -> RegistroSignosVitales:
    presion: PresionArterial | None = None
    if modelo.sistolica_mmhg is not None and modelo.diastolica_mmhg is not None:
        presion = PresionArterial(
            sistolica_mmhg=int(modelo.sistolica_mmhg),
            diastolica_mmhg=int(modelo.diastolica_mmhg),
        )

    lectura = Lectura(
        medida_en=modelo.medida_en,
        origen=Origen(modelo.origen),
        temperatura_c=float(modelo.temperatura_c) if modelo.temperatura_c is not None else None,
        spo2_pct=int(modelo.spo2_pct) if modelo.spo2_pct is not None else None,
        presion=presion,
        frecuencia_cardiaca_lpm=(
            int(modelo.frecuencia_cardiaca_lpm)
            if modelo.frecuencia_cardiaca_lpm is not None
            else None
        ),
        peso_kg=float(modelo.peso_kg) if modelo.peso_kg is not None else None,
    )
    return RegistroSignosVitales(
        id=modelo.id,
        consulta_id=ConsultaId(modelo.consulta_id),
        medico_id=MedicoId(modelo.medico_id),
        lectura=lectura,
        alertas=evaluar_alertas(lectura),
        validada_en=modelo.validada_en,
    )


class RepositorioSignosSQLAlchemy:
    """Implementación de RepositorioSignosVitales aislada por medico_id."""

    def __init__(self, sesion: Session) -> None:
        self._sesion = sesion

    def guardar(self, registro: RegistroSignosVitales) -> RegistroSignosVitales:
        lectura = registro.lectura
        modelo = SignoVitalORM(
            id=registro.id,
            consulta_id=registro.consulta_id,
            medico_id=registro.medico_id,
            medida_en=lectura.medida_en,
            temperatura_c=lectura.temperatura_c,
            spo2_pct=lectura.spo2_pct,
            sistolica_mmhg=lectura.presion.sistolica_mmhg if lectura.presion else None,
            diastolica_mmhg=lectura.presion.diastolica_mmhg if lectura.presion else None,
            frecuencia_cardiaca_lpm=lectura.frecuencia_cardiaca_lpm,
            peso_kg=lectura.peso_kg,
            origen=lectura.origen.value,
            alertas=registro.codigos_alerta,
            validada_en=registro.validada_en,
        )
        self._sesion.add(modelo)
        self._sesion.commit()
        self._sesion.refresh(modelo)
        return _a_dominio(modelo)

    def listar_por_consulta(
        self,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
        *,
        solo_pendientes: bool = False,
    ) -> list[RegistroSignosVitales]:
        stmt = select(SignoVitalORM).where(
            SignoVitalORM.medico_id == medico_id,
            SignoVitalORM.consulta_id == consulta_id,
        )
        if solo_pendientes:
            stmt = stmt.where(SignoVitalORM.validada_en.is_(None))
        stmt = stmt.order_by(SignoVitalORM.medida_en.asc())
        filas = self._sesion.execute(stmt).scalars().all()
        return [_a_dominio(fila) for fila in filas]

    def actualizar_validaciones(
        self,
        registros: list[RegistroSignosVitales],
    ) -> None:
        if not registros:
            return
        for registro in registros:
            stmt = (
                update(SignoVitalORM)
                .where(
                    SignoVitalORM.id == registro.id,
                    SignoVitalORM.medico_id == registro.medico_id,
                )
                .values(validada_en=registro.validada_en)
            )
            self._sesion.execute(stmt)
        self._sesion.commit()


class ValidadorConsultaSignosSQLAlchemy:
    """Verifica en solo lectura que la consulta sea del médico y esté activa."""

    def __init__(self, sesion: Session) -> None:
        self._sesion = sesion

    def _obtener_estado(
        self,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
    ) -> str:
        fila = (
            self._sesion.execute(
                SQL_CONSULTA_ESTADO,
                {"consulta_id": consulta_id, "medico_id": medico_id},
            )
            .mappings()
            .first()
        )
        if fila is None:
            raise NoEncontradoError("Consulta no encontrada.")
        return str(fila["estado"])

    def verificar_pertenencia(
        self,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
    ) -> None:
        self._obtener_estado(medico_id, consulta_id)

    def verificar_consulta_activa(
        self,
        medico_id: MedicoId,
        consulta_id: ConsultaId,
    ) -> None:
        estado = self._obtener_estado(medico_id, consulta_id)
        if estado not in ESTADOS_ACTIVOS_SIGNOS:
            raise ErrorAplicacion(
                mensaje=(
                    "No se pueden registrar ni validar signos cuando la consulta está en "
                    f"estado '{estado}'."
                ),
                codigo="consulta_no_activa",
                status_code=409,
            )
