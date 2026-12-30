import { createContext, useCallback, useContext, useMemo, useState, type ReactNode } from 'react';

import {
  BORRADOR_PACIENTE_INICIAL,
  formatearFechaNacimientoDisplay,
  generarSiguienteNumeroHc,
  parsearDecimalOpcional,
  parsearFechaNacimientoDisplay,
  type BorradorNuevoPaciente,
} from '@contexts/pacientes-agenda/application/validarPaciente';
import {
  obtenerAlergiasActivas,
  type Antecedente,
  type ExpedientePaciente,
  type Paciente,
} from '@contexts/pacientes-agenda/domain';
import { crearId, type MedicoId, type PacienteId } from '@shared/kernel';

export interface ResumenConsultaHistorial {
  readonly id: string;
  readonly fechaTexto: string;
  readonly titulo: string;
  readonly tratamientoResumen: string;
}

export interface EstadoPacientesAgenda {
  readonly expedientes: readonly ExpedientePaciente[];
  readonly pacienteSeleccionadoId: PacienteId | null;
  readonly borradorRegistro: BorradorNuevoPaciente;
  readonly obtenerExpediente: (
    pacienteId?: PacienteId | string | null,
  ) => ExpedientePaciente | null;
  readonly obtenerHistorialConsultas: (
    pacienteId: PacienteId,
  ) => readonly ResumenConsultaHistorial[];
  readonly seleccionarPaciente: (pacienteId: PacienteId) => void;
  readonly actualizarBorrador: (cambios: Partial<BorradorNuevoPaciente>) => void;
  readonly reiniciarBorrador: () => void;
  readonly cargarPacienteEnBorrador: (pacienteId: PacienteId) => void;
  readonly guardarPacienteDesdeBorrador: () => PacienteId | null;
  readonly actualizarConsentimientoPaciente: (pacienteId: PacienteId, autorizado: boolean) => void;
}

const PacientesContext = createContext<EstadoPacientesAgenda | null>(null);

const HISTORIAL_MOCK_POR_HC: Readonly<Record<string, readonly ResumenConsultaHistorial[]>> = {
  'HC-0001': [
    {
      id: 'hist-01',
      fechaTexto: '29 dic 2026',
      titulo: 'Faringitis aguda · Fiebre 38,4 °C',
      tratamientoResumen: 'Paracetamol 500 mg · Azitromicina 500 mg',
    },
    {
      id: 'hist-02',
      fechaTexto: '03 abr 2026',
      titulo: 'Lumbalgia mecánica aguda',
      tratamientoResumen: 'Paracetamol 500 mg + calor local',
    },
    {
      id: 'hist-03',
      fechaTexto: '19 nov 2025',
      titulo: 'Chequeo preventivo anual',
      tratamientoResumen: 'Sin medicación · Exámenes OK',
    },
  ],
  'HC-0002': [
    {
      id: 'hist-04',
      fechaTexto: '12 nov 2026',
      titulo: 'Control de hipertensión arterial',
      tratamientoResumen: 'Continuar Losartán 50 mg cada 24 h',
    },
  ],
  'HC-0004': [
    {
      id: 'hist-05',
      fechaTexto: '05 oct 2026',
      titulo: 'Control de asma bronquial leve',
      tratamientoResumen: 'Salbutamol inhalador (SOS)',
    },
  ],
};

export interface PacientesProviderProps {
  readonly medicoId: MedicoId;
  readonly pacientesIniciales: readonly Paciente[];
  readonly antecedentesIniciales: readonly Antecedente[];
  readonly children: ReactNode;
}

/**
 * Proveedor de estado local de Pacientes y Expediente (HC) para Sprint 1 (sin backend).
 * Recibe los mocks por inyección desde `App.tsx` respetando `eslint-plugin-boundaries`.
 */
export function PacientesProvider({
  medicoId,
  pacientesIniciales,
  antecedentesIniciales,
  children,
}: PacientesProviderProps) {
  const [pacientes, setPacientes] = useState<readonly Paciente[]>(pacientesIniciales);
  const [antecedentes, setAntecedentes] = useState<readonly Antecedente[]>(antecedentesIniciales);
  const [pacienteSeleccionadoId, setPacienteSeleccionadoId] = useState<PacienteId | null>(
    pacientesIniciales[0]?.id ?? null,
  );
  const [borradorRegistro, setBorradorRegistro] =
    useState<BorradorNuevoPaciente>(BORRADOR_PACIENTE_INICIAL);

  const expedientes = useMemo<readonly ExpedientePaciente[]>(
    () =>
      pacientes.map((paciente) => {
        const items = antecedentes.filter((ant) => ant.paciente_id === paciente.id && ant.activo);
        return {
          paciente,
          antecedentes: items,
          alergias: obtenerAlergiasActivas(items),
        };
      }),
    [antecedentes, pacientes],
  );

  const obtenerExpediente = useCallback(
    (pacienteId?: PacienteId | string | null): ExpedientePaciente | null => {
      if (pacienteId) {
        const encontrado = expedientes.find((exp) => exp.paciente.id === pacienteId);
        if (encontrado) {
          return encontrado;
        }
      }
      if (pacienteSeleccionadoId) {
        const seleccionado = expedientes.find((exp) => exp.paciente.id === pacienteSeleccionadoId);
        if (seleccionado) {
          return seleccionado;
        }
      }
      return expedientes[0] ?? null;
    },
    [expedientes, pacienteSeleccionadoId],
  );

  const obtenerHistorialConsultas = useCallback(
    (pacienteId: PacienteId): readonly ResumenConsultaHistorial[] => {
      const paciente = pacientes.find((item) => item.id === pacienteId);
      if (!paciente) {
        return [];
      }
      return HISTORIAL_MOCK_POR_HC[paciente.numero_hc] ?? [];
    },
    [pacientes],
  );

  const seleccionarPaciente = useCallback((pacienteId: PacienteId) => {
    setPacienteSeleccionadoId(pacienteId);
  }, []);

  const actualizarBorrador = useCallback((cambios: Partial<BorradorNuevoPaciente>) => {
    setBorradorRegistro((prev) => ({ ...prev, ...cambios }));
  }, []);

  const reiniciarBorrador = useCallback(() => {
    setBorradorRegistro(BORRADOR_PACIENTE_INICIAL);
  }, []);

  const cargarPacienteEnBorrador = useCallback(
    (pacienteId: PacienteId) => {
      const exp = expedientes.find((item) => item.paciente.id === pacienteId);
      if (!exp) {
        return;
      }
      const cronicas = exp.antecedentes
        .filter((a) => a.tipo === 'enfermedad_cronica')
        .map((a) => a.descripcion);
      const medicacion = exp.antecedentes
        .filter((a) => a.tipo === 'medicacion_habitual')
        .map((a) => a.descripcion)
        .join(', ');
      const alergiasLista = exp.alergias.map((a) => a.descripcion);

      setBorradorRegistro({
        editandoPacienteId: exp.paciente.id,
        nombres: exp.paciente.nombres,
        cedula: exp.paciente.cedula,
        fechaNacimientoTexto: formatearFechaNacimientoDisplay(exp.paciente.fecha_nacimiento),
        sexo: exp.paciente.sexo,
        telefonoEmergencia: exp.paciente.telefono_emergencia ?? '',
        idioma: exp.paciente.idioma,
        grupoSanguineo: exp.paciente.grupo_sanguineo ?? '',
        pesoKgTexto: exp.paciente.peso_kg !== null ? String(exp.paciente.peso_kg) : '',
        tallaMTexto: exp.paciente.talla_m !== null ? String(exp.paciente.talla_m) : '',
        alergias: alergiasLista,
        sinAlergias: alergiasLista.length === 0,
        enfermedadesCronicas: cronicas,
        sinEnfermedadesCronicas: cronicas.length === 0,
        medicacionHabitual: medicacion,
        consentimientoAudio: exp.paciente.consentimiento_audio,
      });
    },
    [expedientes],
  );

  const guardarPacienteDesdeBorrador = useCallback((): PacienteId | null => {
    // Regla LOPDP (RN-04): defensa en profundidad; nunca guardar sin Consentimiento de Audio.
    if (!borradorRegistro.consentimientoAudio) {
      return null;
    }

    const fechaIso = parsearFechaNacimientoDisplay(borradorRegistro.fechaNacimientoTexto);
    if (!fechaIso) {
      return null;
    }

    const ahoraIso = new Date().toISOString();
    const peso = parsearDecimalOpcional(borradorRegistro.pesoKgTexto);
    const talla = parsearDecimalOpcional(borradorRegistro.tallaMTexto);

    const esEdicion = Boolean(borradorRegistro.editandoPacienteId);
    const pacienteId = esEdicion
      ? crearId<'Paciente'>(borradorRegistro.editandoPacienteId as string)
      : crearId<'Paciente'>(`local-pac-${Date.now()}`);

    const pacienteExistente = esEdicion
      ? pacientes.find((item) => item.id === pacienteId)
      : undefined;

    const nuevoPaciente: Paciente = {
      id: pacienteId,
      medico_id: medicoId,
      numero_hc:
        pacienteExistente?.numero_hc ??
        generarSiguienteNumeroHc(pacientes.map((item) => item.numero_hc)),
      nombres: borradorRegistro.nombres.trim(),
      cedula: borradorRegistro.cedula.trim(),
      fecha_nacimiento: fechaIso,
      sexo: borradorRegistro.sexo,
      idioma: borradorRegistro.idioma,
      telefono_emergencia: borradorRegistro.telefonoEmergencia.trim() || null,
      grupo_sanguineo: borradorRegistro.grupoSanguineo.trim() || null,
      peso_kg: peso !== null && !Number.isNaN(peso) ? peso : null,
      talla_m: talla !== null && !Number.isNaN(talla) ? talla : null,
      consentimiento_audio: true,
      consentimiento_audio_en: pacienteExistente?.consentimiento_audio_en ?? ahoraIso,
      creado_en: pacienteExistente?.creado_en ?? ahoraIso,
    };

    const nuevosAntecedentes: Antecedente[] = [];
    if (!borradorRegistro.sinAlergias) {
      borradorRegistro.alergias.forEach((descripcion, idx) => {
        nuevosAntecedentes.push({
          id: crearId<'Antecedente'>(`local-alg-${Date.now()}-${idx}`),
          paciente_id: pacienteId,
          medico_id: medicoId,
          tipo: 'alergia',
          descripcion,
          severidad: descripcion.toLowerCase().includes('penicilina') ? 'grave' : 'moderada',
          activo: true,
          creado_en: ahoraIso,
        });
      });
    }

    if (!borradorRegistro.sinEnfermedadesCronicas) {
      borradorRegistro.enfermedadesCronicas.forEach((descripcion, idx) => {
        nuevosAntecedentes.push({
          id: crearId<'Antecedente'>(`local-cro-${Date.now()}-${idx}`),
          paciente_id: pacienteId,
          medico_id: medicoId,
          tipo: 'enfermedad_cronica',
          descripcion,
          severidad: 'moderada',
          activo: true,
          creado_en: ahoraIso,
        });
      });
    }

    if (borradorRegistro.medicacionHabitual.trim()) {
      nuevosAntecedentes.push({
        id: crearId<'Antecedente'>(`local-med-${Date.now()}`),
        paciente_id: pacienteId,
        medico_id: medicoId,
        tipo: 'medicacion_habitual',
        descripcion: borradorRegistro.medicacionHabitual.trim(),
        severidad: null,
        activo: true,
        creado_en: ahoraIso,
      });
    }

    setPacientes((prev) =>
      esEdicion
        ? prev.map((item) => (item.id === pacienteId ? nuevoPaciente : item))
        : [nuevoPaciente, ...prev],
    );
    setAntecedentes((prev) => [
      ...prev.filter((item) => item.paciente_id !== pacienteId),
      ...nuevosAntecedentes,
    ]);
    setPacienteSeleccionadoId(pacienteId);
    setBorradorRegistro(BORRADOR_PACIENTE_INICIAL);

    return pacienteId;
  }, [borradorRegistro, medicoId, pacientes]);

  const actualizarConsentimientoPaciente = useCallback(
    (pacienteId: PacienteId, autorizado: boolean) => {
      const ahoraIso = autorizado ? new Date().toISOString() : null;
      setPacientes((prev) =>
        prev.map((item) =>
          item.id === pacienteId
            ? {
                ...item,
                consentimiento_audio: autorizado,
                consentimiento_audio_en: ahoraIso,
              }
            : item,
        ),
      );
    },
    [],
  );

  const value = useMemo<EstadoPacientesAgenda>(
    () => ({
      expedientes,
      pacienteSeleccionadoId,
      borradorRegistro,
      obtenerExpediente,
      obtenerHistorialConsultas,
      seleccionarPaciente,
      actualizarBorrador,
      reiniciarBorrador,
      cargarPacienteEnBorrador,
      guardarPacienteDesdeBorrador,
      actualizarConsentimientoPaciente,
    }),
    [
      actualizarBorrador,
      actualizarConsentimientoPaciente,
      borradorRegistro,
      cargarPacienteEnBorrador,
      expedientes,
      guardarPacienteDesdeBorrador,
      obtenerExpediente,
      obtenerHistorialConsultas,
      pacienteSeleccionadoId,
      reiniciarBorrador,
      seleccionarPaciente,
    ],
  );

  return <PacientesContext.Provider value={value}>{children}</PacientesContext.Provider>;
}

/** Hook de acceso al estado local de Pacientes y Expediente (HC). */
export function usePacientes(): EstadoPacientesAgenda {
  const ctx = useContext(PacientesContext);
  if (!ctx) {
    throw new Error('usePacientes debe usarse dentro de PacientesProvider.');
  }
  return ctx;
}
