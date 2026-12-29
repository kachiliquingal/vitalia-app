"""Repositorios SQLAlchemy de Pacientes y Antecedentes, aislados por medico_id."""

from decimal import Decimal
from uuid import UUID

from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.compartido.errores import ConflictoError
from app.compartido.ids import MedicoId, PacienteId
from app.contextos.pacientes_agenda.dominio.antecedente import (
    Antecedente,
    SeveridadAntecedente,
    TipoAntecedente,
)
from app.contextos.pacientes_agenda.dominio.paciente import IdiomaTipo, Paciente, SexoTipo
from app.contextos.pacientes_agenda.infraestructura.modelos import AntecedenteORM, PacienteORM


def _paciente_a_dominio(modelo: PacienteORM) -> Paciente:
    return Paciente.reconstruir(
        id=PacienteId(modelo.id),
        medico_id=MedicoId(modelo.medico_id),
        numero_hc=modelo.numero_hc,
        nombres=modelo.nombres,
        cedula=modelo.cedula,
        fecha_nacimiento=modelo.fecha_nacimiento,
        sexo=SexoTipo(modelo.sexo),
        idioma=IdiomaTipo(modelo.idioma),
        telefono_emergencia=modelo.telefono_emergencia,
        grupo_sanguineo=modelo.grupo_sanguineo,
        peso_kg=float(modelo.peso_kg) if modelo.peso_kg is not None else None,
        talla_m=float(modelo.talla_m) if modelo.talla_m is not None else None,
        consentimiento_audio=modelo.consentimiento_audio,
        consentimiento_audio_en=modelo.consentimiento_audio_en,
        creado_en=modelo.creado_en,
    )


def _antecedente_a_dominio(modelo: AntecedenteORM) -> Antecedente:
    return Antecedente(
        id=modelo.id,
        paciente_id=PacienteId(modelo.paciente_id),
        medico_id=MedicoId(modelo.medico_id),
        tipo=TipoAntecedente(modelo.tipo),
        descripcion=modelo.descripcion,
        severidad=SeveridadAntecedente(modelo.severidad) if modelo.severidad else None,
        activo=modelo.activo,
        creado_en=modelo.creado_en,
    )


class RepositorioPacientesSQLAlchemy:
    """Implementación de RepositorioPacientes sobre PostgreSQL."""

    def __init__(self, sesion: Session) -> None:
        self._sesion = sesion

    def obtener_por_id(self, medico_id: MedicoId, paciente_id: PacienteId) -> Paciente | None:
        consulta = select(PacienteORM).where(
            PacienteORM.id == paciente_id,
            PacienteORM.medico_id == medico_id,
        )
        modelo = self._sesion.execute(consulta).scalar_one_or_none()
        return _paciente_a_dominio(modelo) if modelo is not None else None

    def listar(self, medico_id: MedicoId, busqueda: str | None = None) -> list[Paciente]:
        consulta = (
            select(PacienteORM)
            .where(PacienteORM.medico_id == medico_id)
            .order_by(PacienteORM.nombres.asc())
        )
        if busqueda and busqueda.strip():
            patron = f"%{busqueda.strip()}%"
            consulta = consulta.where(
                or_(
                    PacienteORM.nombres.ilike(patron),
                    PacienteORM.cedula.ilike(patron),
                    PacienteORM.numero_hc.ilike(patron),
                )
            )
        filas = self._sesion.execute(consulta).scalars().all()
        return [_paciente_a_dominio(f) for f in filas]

    def existe_cedula(
        self,
        medico_id: MedicoId,
        cedula: str,
        excluir_paciente_id: PacienteId | None = None,
    ) -> bool:
        consulta = select(PacienteORM.id).where(
            PacienteORM.medico_id == medico_id,
            PacienteORM.cedula == cedula,
        )
        if excluir_paciente_id is not None:
            consulta = consulta.where(PacienteORM.id != excluir_paciente_id)
        return self._sesion.execute(consulta).first() is not None

    def guardar(self, paciente: Paciente) -> Paciente:
        consulta = select(PacienteORM).where(
            PacienteORM.id == paciente.id,
            PacienteORM.medico_id == paciente.medico_id,
        )
        modelo = self._sesion.execute(consulta).scalar_one_or_none()
        peso = Decimal(str(paciente.peso_kg)) if paciente.peso_kg is not None else None
        talla = Decimal(str(paciente.talla_m)) if paciente.talla_m is not None else None

        if modelo is None:
            modelo = PacienteORM(
                id=paciente.id,
                medico_id=paciente.medico_id,
                nombres=paciente.nombres,
                cedula=paciente.cedula,
                fecha_nacimiento=paciente.fecha_nacimiento,
                sexo=paciente.sexo.value,
                idioma=paciente.idioma.value,
                telefono_emergencia=paciente.telefono_emergencia,
                grupo_sanguineo=paciente.grupo_sanguineo,
                peso_kg=peso,
                talla_m=talla,
                consentimiento_audio=paciente.consentimiento_audio,
                consentimiento_audio_en=paciente.consentimiento_audio_en,
            )
            self._sesion.add(modelo)
        else:
            modelo.nombres = paciente.nombres
            modelo.cedula = paciente.cedula
            modelo.fecha_nacimiento = paciente.fecha_nacimiento
            modelo.sexo = paciente.sexo.value
            modelo.idioma = paciente.idioma.value
            modelo.telefono_emergencia = paciente.telefono_emergencia
            modelo.grupo_sanguineo = paciente.grupo_sanguineo
            modelo.peso_kg = peso
            modelo.talla_m = talla

        try:
            self._sesion.commit()
        except IntegrityError as exc:
            self._sesion.rollback()
            raise ConflictoError(
                "Ya existe un paciente registrado con esa cédula para este médico."
            ) from exc

        self._sesion.refresh(modelo)
        return _paciente_a_dominio(modelo)


class RepositorioAntecedentesSQLAlchemy:
    """Implementación de RepositorioAntecedentes sobre PostgreSQL."""

    def __init__(self, sesion: Session) -> None:
        self._sesion = sesion

    def listar_por_paciente(
        self,
        medico_id: MedicoId,
        paciente_id: PacienteId,
        solo_activos: bool = True,
    ) -> list[Antecedente]:
        consulta = select(AntecedenteORM).where(
            AntecedenteORM.medico_id == medico_id,
            AntecedenteORM.paciente_id == paciente_id,
        )
        if solo_activos:
            consulta = consulta.where(AntecedenteORM.activo.is_(True))
        consulta = consulta.order_by(AntecedenteORM.creado_en.desc())
        filas = self._sesion.execute(consulta).scalars().all()
        return [_antecedente_a_dominio(f) for f in filas]

    def crear(self, antecedente: Antecedente) -> Antecedente:
        modelo = AntecedenteORM(
            id=antecedente.id,
            paciente_id=antecedente.paciente_id,
            medico_id=antecedente.medico_id,
            tipo=antecedente.tipo.value,
            descripcion=antecedente.descripcion,
            severidad=antecedente.severidad.value if antecedente.severidad else None,
            activo=antecedente.activo,
        )
        self._sesion.add(modelo)
        self._sesion.commit()
        self._sesion.refresh(modelo)
        return _antecedente_a_dominio(modelo)

    def desactivar(
        self,
        medico_id: MedicoId,
        paciente_id: PacienteId,
        antecedente_id: UUID,
    ) -> bool:
        consulta = select(AntecedenteORM).where(
            AntecedenteORM.id == antecedente_id,
            AntecedenteORM.paciente_id == paciente_id,
            AntecedenteORM.medico_id == medico_id,
            AntecedenteORM.activo.is_(True),
        )
        modelo = self._sesion.execute(consulta).scalar_one_or_none()
        if modelo is None:
            return False
        modelo.activo = False
        self._sesion.commit()
        return True
