import argparse
import os
import sys

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from core.machine import load_machine
from core.simulator import Simulator


def main():
    parser = argparse.ArgumentParser(description="Laboratorio de maquinas de Turing")
    parser.add_argument("machine", nargs="?", help="Nombre o ruta del archivo JSON")
    parser.add_argument("input", nargs="?", default="", help="Cadena de entrada")
    parser.add_argument("--max-steps", type=int, default=10000)
    parser.add_argument("--trace", action="store_true", help="Mostrar la traza")
    args = parser.parse_args()

    machine_path = args.machine
    if machine_path and not os.path.isabs(machine_path) and os.path.dirname(machine_path) == "":
        machine_path = os.path.join("machines", machine_path)
    if not machine_path:
        machine_path = input("Archivo de maquina (.json): ").strip()
    text = args.input if args.input != "" else input("Cadena de entrada: ")

    machine = load_machine(machine_path)
    simulator = Simulator(machine, text)
    result = simulator.run(args.max_steps)
    if args.trace:
        for configuration in simulator.trace:
            print(
                "Paso {step}: estado={state}, cinta={tape}, cabeza={head_position}".format(
                    **configuration
                )
            )
    print("Resultado:", result)
    print("Pasos:", simulator.steps)


if __name__ == "__main__":
    main()