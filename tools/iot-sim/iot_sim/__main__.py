"""Punto de entrada: `python -m iot_sim` (o `npm start` en tools/iot-sim).

Emite una lectura en JSON por línea en la salida estándar. Los mensajes
para la persona (inicio, envíos y cierre) van a la salida de errores, así la
salida estándar se puede redirigir a un archivo o a otro programa.

Con `--enviar` (o `ENVIAR=true`) además envía cada lectura a core-api con el
usuario de `CORE_API_EMAIL` y `CORE_API_PASSWORD`, a la consulta activa del médico.

Ejemplos:
    npm start                                   # escenario normal, sin fin
    npm start -- --escenario fiebre
    npm start -- --escenario spo2-baja --intervalo 1 --cantidad 5
    npm start -- --escenario fiebre --enviar    # envía a core-api
"""

import argparse
import os
import sys
import time

from iot_sim.cliente_core_api import (
    ClienteCoreApi,
    CoreApiNoDisponible,
    CredencialesInvalidas,
    LecturaRechazada,
    SinConsultaActiva,
)
from iot_sim.config import Configuracion, cargar_archivo_env, cargar_configuracion
from iot_sim.escenarios import Escenario
from iot_sim.generador import GeneradorLecturas

ESCENARIOS = [escenario.value for escenario in Escenario]


def crear_parser(
    escenario_por_defecto: str, intervalo_por_defecto: float, enviar_por_defecto: bool = False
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
    parser.add_argument(
        "--enviar",
        action="store_true",
        default=enviar_por_defecto,
        help="enviar cada lectura a core-api (requiere CORE_API_EMAIL y CORE_API_PASSWORD)",
    )
    return parser


def crear_cliente(configuracion: Configuracion) -> ClienteCoreApi:
    assert configuracion.email is not None and configuracion.password is not None
    return ClienteCoreApi(
        configuracion.core_api_url,
        configuracion.email,
        configuracion.password,
        timeout_seg=configuracion.timeout_seg,
    )


def _describir_alertas(guardada: dict[str, object]) -> str:
    alertas = guardada.get("alertas") or []
    if not isinstance(alertas, list) or not alertas:
        return "sin alertas"
    return ", ".join(f"{a.get('codigo')} ({a.get('severidad')})" for a in alertas)


def enviar_lecturas(
    cliente: ClienteCoreApi,
    generador: GeneradorLecturas,
    *,
    cantidad: int,
    intervalo: float,
    espera_reintento: float,
) -> tuple[int, int]:
    """Genera y envía lecturas hasta `cantidad` (0 = sin fin) o Ctrl+C.

    Devuelve (emitidas, enviadas). Propaga CredencialesInvalidas, porque reintentar
    con un usuario o contraseña incorrectos no sirve.
    """
    emitidas = enviadas = 0
    try:
        while cantidad == 0 or emitidas < cantidad:
            lectura = generador.siguiente()
            print(lectura.a_json(), flush=True)
            emitidas += 1
            espera = intervalo
            try:
                guardada = cliente.enviar_lectura(lectura.a_dict())
                enviadas += 1
                print(
                    f"Enviada a la consulta {cliente.consulta_id} · {_describir_alertas(guardada)}",
                    file=sys.stderr,
                )
            except SinConsultaActiva:
                print(
                    "Sin consulta activa: inicia una consulta con el médico demo "
                    f"(POST /consultas/iniciar). Reintento en {espera_reintento} s.",
                    file=sys.stderr,
                )
                espera = espera_reintento
            except LecturaRechazada as error:
                print(f"core-api rechazó la lectura · {error}", file=sys.stderr)
            except CoreApiNoDisponible as error:
                print(f"{error} Reintento en {espera_reintento} s.", file=sys.stderr)
                espera = espera_reintento
            if cantidad == 0 or emitidas < cantidad:
                time.sleep(espera)
    except KeyboardInterrupt:
        pass
    return emitidas, enviadas


def main(argumentos: list[str] | None = None) -> int:
    cargar_archivo_env()
    configuracion = cargar_configuracion()
    enviar_por_defecto = os.getenv("ENVIAR", "").strip().lower() in {"1", "true", "si", "sí"}
    parser = crear_parser(configuracion.escenario, configuracion.intervalo_seg, enviar_por_defecto)
    args = parser.parse_args(argumentos)
    if args.escenario not in ESCENARIOS:
        parser.error(f"ESCENARIO={args.escenario!r} no existe; usa uno de: {', '.join(ESCENARIOS)}")
    if args.intervalo < 0 or args.cantidad < 0:
        parser.error("--intervalo y --cantidad no pueden ser negativos")
    if args.enviar and not (configuracion.email and configuracion.password):
        parser.error(
            "--enviar necesita CORE_API_EMAIL y CORE_API_PASSWORD (por ejemplo, en "
            "tools/iot-sim/.env; mira .env.example)"
        )

    generador = GeneradorLecturas(Escenario(args.escenario), semilla=args.semilla)
    destino = f" · enviando a {configuracion.core_api_url}" if args.enviar else ""
    print(
        f"Simulador IoT de VITALIA+ · escenario: {args.escenario} · "
        f"intervalo: {args.intervalo} s{destino} · Ctrl+C para detener",
        file=sys.stderr,
    )

    if args.enviar:
        return _main_enviar(configuracion, generador, args)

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


def _main_enviar(
    configuracion: Configuracion, generador: GeneradorLecturas, args: argparse.Namespace
) -> int:
    cliente = crear_cliente(configuracion)
    emitidas = enviadas = 0
    try:
        emitidas, enviadas = enviar_lecturas(
            cliente,
            generador,
            cantidad=args.cantidad,
            intervalo=args.intervalo,
            espera_reintento=configuracion.espera_reintento_seg,
        )
    except CredencialesInvalidas as error:
        print(f"{error} Revisa CORE_API_EMAIL y CORE_API_PASSWORD.", file=sys.stderr)
        return 2
    finally:
        cliente.cerrar()

    print(
        f"Simulador detenido · lecturas emitidas: {emitidas} · enviadas: {enviadas}",
        file=sys.stderr,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
