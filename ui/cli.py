import argparse
import os
import sys

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from core.multitape import create_simulator_from_json


def resolve_machine_path(machine_path):
    """Resuelve nombres cortos relativos a la carpeta machines/ del proyecto."""
    cleaned = machine_path.strip()
    if not os.path.isabs(cleaned) and os.path.dirname(cleaned) == "":
        return os.path.join(PROJECT_ROOT, "machines", cleaned)
    return cleaned


def main():
    parser = argparse.ArgumentParser(description="Laboratorio de maquinas de Turing")
    parser.add_argument("machine", nargs="?", help="Nombre o ruta del archivo JSON")
    parser.add_argument("input", nargs="?", default=None, help="Cadena de entrada")
    parser.add_argument("--max-steps", type=int, default=10000)
    parser.add_argument("--trace", action="store_true", help="Mostrar la traza")
    args = parser.parse_args()

    raw_machine = args.machine
    if not raw_machine:
        raw_machine = input("Archivo de maquina (.json): ")
    machine_path = resolve_machine_path(raw_machine)
    text = args.input if args.input is not None else input("Cadena de entrada: ")

    simulator = create_simulator_from_json(machine_path, text)

    result = simulator.run(args.max_steps)
    if args.trace:
        for configuration in simulator.trace:
            if "tapes" in configuration:
                print(
                    "Paso {step}: estado={state}, cintas={tapes}, cabezas={head_positions}".format(
                        **configuration
                    )
                )
            else:
                print(
                    "Paso {step}: estado={state}, cinta={tape}, cabeza={head_position}".format(
                        **configuration
                    )
                )
    print("Resultado:", result)
    print("Pasos:", simulator.steps)


if __name__ == "__main__":
    main()