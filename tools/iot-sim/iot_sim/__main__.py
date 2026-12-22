"""Punto de entrada: `python -m iot_sim`.

Por ahora solo muestra la configuración. Las lecturas, los escenarios de
demo y el envío a core-api llegan en IOT-00 a IOT-05.
"""

from iot_sim.config import cargar_configuracion


def main() -> None:
    configuracion = cargar_configuracion()
    print(
        "Simulador IoT de VITALIA+ listo. "
        f"Destino: {configuracion.core_api_url} · intervalo: {configuracion.intervalo_seg} s"
    )


if __name__ == "__main__":
    main()
