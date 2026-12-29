import { useCallback, useEffect, useRef, useState } from 'react';

/** Estados visuales y funcionales del dictado por voz (reposo → escuchando → procesando). */
export type EstadoDictado = 'reposo' | 'escuchando' | 'procesando';

export interface OpcionesDictadoSimulado {
  /** Texto simulado que se entregará al finalizar el procesamiento (editable por el Médico). */
  readonly textoSimulado: string;
  /** Callback ejecutado cuando el texto simulado queda listo para insertarse en el campo. */
  readonly onTextoDictado: (texto: string) => void;
  /** Duración máxima simulada de escucha antes de pasar automáticamente a procesando. */
  readonly duracionEscuchaMs?: number;
  /** Duración simulada de procesamiento antes de devolver el texto. */
  readonly duracionProcesadoMs?: number;
}

export interface ControlDictadoSimulado {
  readonly estado: EstadoDictado;
  readonly textoInsertadoReciente: boolean;
  readonly alternarDictado: () => void;
  readonly cancelar: () => void;
}

/**
 * Hook de dictado simulado (Sprint 1 · sin captura de audio ni permisos nativos).
 * Recorre el flujo `reposo → escuchando → procesando → reposo` y entrega texto editable.
 */
export function useDictadoSimulado({
  textoSimulado,
  onTextoDictado,
  duracionEscuchaMs = 1800,
  duracionProcesadoMs = 700,
}: OpcionesDictadoSimulado): ControlDictadoSimulado {
  const [estado, setEstado] = useState<EstadoDictado>('reposo');
  const [textoInsertadoReciente, setTextoInsertadoReciente] = useState(false);

  const timerEscuchaRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const timerProcesadoRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const callbackRef = useRef(onTextoDictado);
  const textoRef = useRef(textoSimulado);

  useEffect(() => {
    callbackRef.current = onTextoDictado;
    textoRef.current = textoSimulado;
  }, [onTextoDictado, textoSimulado]);

  const limpiarTimers = useCallback(() => {
    if (timerEscuchaRef.current !== null) {
      clearTimeout(timerEscuchaRef.current);
      timerEscuchaRef.current = null;
    }
    if (timerProcesadoRef.current !== null) {
      clearTimeout(timerProcesadoRef.current);
      timerProcesadoRef.current = null;
    }
  }, []);

  useEffect(() => limpiarTimers, [limpiarTimers]);

  const pasarAProcesando = useCallback(() => {
    limpiarTimers();
    setEstado('procesando');
    timerProcesadoRef.current = setTimeout(() => {
      timerProcesadoRef.current = null;
      callbackRef.current(textoRef.current);
      setEstado('reposo');
      setTextoInsertadoReciente(true);
    }, duracionProcesadoMs);
  }, [duracionProcesadoMs, limpiarTimers]);

  const alternarDictado = useCallback(() => {
    if (estado === 'procesando') {
      return;
    }
    if (estado === 'escuchando') {
      pasarAProcesando();
      return;
    }
    limpiarTimers();
    setTextoInsertadoReciente(false);
    setEstado('escuchando');
    timerEscuchaRef.current = setTimeout(() => {
      timerEscuchaRef.current = null;
      pasarAProcesando();
    }, duracionEscuchaMs);
  }, [duracionEscuchaMs, estado, limpiarTimers, pasarAProcesando]);

  const cancelar = useCallback(() => {
    limpiarTimers();
    setEstado('reposo');
  }, [limpiarTimers]);

  return {
    estado,
    textoInsertadoReciente,
    alternarDictado,
    cancelar,
  };
}
