"""Punto de entrada: `python -m iot_sim` (o `npm start` en tools/iot-sim).

Emite una lectura en JSON por línea en la salida estándar. Los mensajes
para la persona (inicio y cierre) van a la salida de errores, así la salida
estándar se puede redirigir a un archivo o a otro programa.

Ejemplos:
    npm start                                   # escenario normal, sin fin
    npm start -- --escenario fiebre
    npm start -- --escenario spo2-baja --intervalo 1 --cantidad 5
"""

import argparse
import sys
import time

from iot_sim.config import cargar_configuracion
from iot_sim.escenarios import Escenario
from iot_sim.generador import GeneradorLecturas

ESCENARIOS = [escenario.value for escenario in Escenario]


def crear_parser(
    escenario_por_defecto: str, intervalo_por_defecto: float
) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="iot_sim",
        description="Simulador de los equipos médicos de VITALIA+ (lecturas en JSON).",
    )
    parser.add_argument(
        "--escenario",
        choices=ESCENARIOS,
        default=escenario_por_defecto,
        help=f"escenario de demo (por defecto: {escenario_por_defecto})",
    )
    parser.add_argument(
        "--intervalo",
        type=float,
        default=intervalo_por_defecto,
        help=f"segundos entre lecturas (por defecto: {intervalo_por_defecto})",
    )
    parser.add_argument(
        "--cantidad",
        type=int,
        default=0,
        help="número de lecturas; 0 = sin fin hasta Ctrl+C (por defecto: 0)",
    )
    parser.add_argument(
        "--semilla",
        type=int,
        default=None,
        help="semilla para repetir exactamente las mismas lecturas",
    )
    return parser


def main(argumentos: list[str] | None = None) -> int:
    configuracion = cargar_configuracion()
    parser = crear_parser(configuracion.escenario, configuracion.intervalo_seg)
    args = parser.parse_args(argumentos)
    if args.escenario not in ESCENARIOS:
        parser.error(f"ESCENARIO={args.escenario!r} no existe; usa uno de: {', '.join(ESCENARIOS)}")
    if args.intervalo < 0 or args.cantidad < 0:
        parser.error("--intervalo y --cantidad no pueden ser negativos")

    generador = GeneradorLecturas(Escenario(args.escenario), semilla=args.semilla)
    print(
        f"Simulador IoT de VITALIA+ · escenario: {args.escenario} · "
        f"intervalo: {args.intervalo} s · Ctrl+C para detener",
        file=sys.stderr,
    )

    emitidas = 0
    try:
        while args.cantidad == 0 or emitidas < args.cantidad:
            print(generador.siguiente().a_json(), flush=True)
            emitidas += 1
            if args.cantidad == 0 or emitidas < args.cantidad:
                time.sleep(args.intervalo)
    except KeyboardInterrupt:
        pass

    print(f"Simulador detenido · lecturas emitidas: {emitidas}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
