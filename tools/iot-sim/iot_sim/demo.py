"""Comandos de apoyo para la prueba de punta a punta (PF-95) mientras la app no está conectada.

    npm run demo -- iniciar   # inicia la siguiente consulta de la agenda del médico demo
    npm run demo -- signos    # muestra las lecturas guardadas de la consulta activa
    npm run demo -- validar   # el médico valida las lecturas pendientes

Usa el mismo usuario y la misma URL que `--enviar` (`tools/iot-sim/.env`).
"""

import argparse
import sys
from datetime import datetime
from typing import Any

from iot_sim.__main__ import crear_cliente
from iot_sim.cliente_core_api import ClienteCoreApi, CredencialesInvalidas, ErrorCoreApi
from iot_sim.config import cargar_archivo_env, cargar_configuracion

SIN_CONSULTA = "El médico no tiene una consulta activa. Iníciala con: npm run demo -- iniciar"


def _nombre_paciente(cliente: ClienteCoreApi, consulta: dict[str, Any]) -> str:
    try:
        return str(cliente.obtener_paciente(str(consulta["paciente_id"]))["nombres"])
    except (ErrorCoreApi, KeyError):
        return "paciente sin nombre"


def iniciar(cliente: ClienteCoreApi) -> int:
    activa = cliente.obtener_consulta_activa()
    if activa is not None:
        print(
            f"Ya hay una consulta activa: {activa['id']} ({activa['estado']}) "
            f"con {_nombre_paciente(cliente, activa)}. Se usará esa."
        )
        return 0
    programadas = [c for c in cliente.listar_agenda() if c.get("estado") == "programada"]
    if not programadas:
        print(
            "No hay consultas programadas hoy en la agenda del médico. "
            "Recrea los datos de prueba con: npx supabase db reset",
            file=sys.stderr,
        )
        return 1
    siguiente = programadas[0]
    consulta = cliente.iniciar_consulta(str(siguiente["consulta_id"]))
    print(
        f"Consulta iniciada: {consulta['id']} ({consulta['estado']}) "
        f"con {siguiente['paciente_nombres']}."
    )
    return 0


def _valor(valor: object, sufijo: str = "") -> str:
    return "-" if valor is None else f"{valor}{sufijo}"


def _hora_local(iso: str) -> str:
    return datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone().strftime("%H:%M:%S")


def describir_lectura(lectura: dict[str, Any]) -> str:
    sistolica, diastolica = lectura.get("sistolica_mmhg"), lectura.get("diastolica_mmhg")
    presion = "-" if sistolica is None else f"{sistolica}/{diastolica}"
    alertas = (
        ", ".join(f"{a['codigo']} ({a['severidad']})" for a in lectura.get("alertas", []))
        or "sin alertas"
    )
    estado = "validada" if lectura.get("validada_en") else "pendiente"
    return (
        f"{_hora_local(lectura['medida_en'])}  "
        f"T {_valor(lectura.get('temperatura_c'), ' °C')} · "
        f"SpO2 {_valor(lectura.get('spo2_pct'), ' %')} · "
        f"PA {presion} · FC {_valor(lectura.get('frecuencia_cardiaca_lpm'))} · "
        f"{lectura['origen']} · {alertas} · {estado}"
    )


def _resumen(lecturas: list[dict[str, Any]]) -> str:
    validadas = sum(1 for lectura in lecturas if lectura.get("validada_en"))
    return (
        f"{len(lecturas)} lecturas · {len(lecturas) - validadas} pendientes · {validadas} validadas"
    )


def signos(cliente: ClienteCoreApi) -> int:
    activa = cliente.obtener_consulta_activa()
    if activa is None:
        print(SIN_CONSULTA, file=sys.stderr)
        return 1
    lecturas = cliente.listar_signos(str(activa["id"]))
    print(f"Consulta {activa['id']} con {_nombre_paciente(cliente, activa)}")
    for lectura in lecturas:
        print(describir_lectura(lectura))
    print(_resumen(lecturas) if lecturas else "Aún no hay lecturas en esta consulta.")
    return 0


def validar(cliente: ClienteCoreApi) -> int:
    activa = cliente.obtener_consulta_activa()
    if activa is None:
        print(SIN_CONSULTA, file=sys.stderr)
        return 1
    resultado = cliente.validar_signos(str(activa["id"]))
    print(f"Lecturas validadas ahora: {resultado['validadas']}")
    print(_resumen(resultado["lecturas"]))
    return 0


COMANDOS = {"iniciar": iniciar, "signos": signos, "validar": validar}


def main(argumentos: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="iot_sim.demo",
        description="Apoyo para la prueba de punta a punta con el médico demo (PF-95).",
    )
    parser.add_argument("comando", choices=sorted(COMANDOS), help="Qué hacer en core-api")
    args = parser.parse_args(argumentos)

    cargar_archivo_env()
    configuracion = cargar_configuracion()
    if not configuracion.email or not configuracion.password:
        parser.error(
            "faltan CORE_API_EMAIL y CORE_API_PASSWORD (por ejemplo, en tools/iot-sim/.env)"
        )
    cliente = crear_cliente(configuracion)
    try:
        return COMANDOS[args.comando](cliente)
    except CredencialesInvalidas as exc:
        print(f"{exc} Revisa CORE_API_EMAIL y CORE_API_PASSWORD.", file=sys.stderr)
        return 2
    except ErrorCoreApi as exc:
        print(f"core-api: {exc}", file=sys.stderr)
        return 1
    finally:
        cliente.cerrar()


if __name__ == "__main__":
    sys.exit(main())
