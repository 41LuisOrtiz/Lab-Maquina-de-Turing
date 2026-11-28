import csv
import json
import os


def count_cells(tape_or_tapes):
    if isinstance(tape_or_tapes, (list, tuple)):
        return sum(len(set(tape.cells.values())) >= 0 and len(tape.cells) for tape in tape_or_tapes)
    return len(tape_or_tapes.cells)


def export_trace_json(path, trace):
    with open(path, "w", encoding="utf-8") as file:
        json.dump(trace, file, ensure_ascii=False, indent=2)


def export_trace_csv(path, trace):
    with open(path, "w", encoding="utf-8", newline="") as file:
        fieldnames = ["step", "state", "tape", "head_position"]
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        for row in trace:
            writer.writerow({
                "step": row["step"],
                "state": row["state"],
                "tape": row.get("tape", str(row.get("tapes", ""))),
                "head_position": row.get("head_position", str(row.get("head_positions", ""))),
            })


def run_comparison(output_csv, n_max=100):
    from core.machine import load_machine
    from core.simulator import Simulator
    from core.multitape import load_two_tape_machine, TwoTapeSimulator

    root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    m1 = load_machine(os.path.join(root, "machines", "anbn.json"))
    m1p = load_two_tape_machine(os.path.join(root, "machines", "anbn_2tapes.json"))
    with open(output_csv, "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["entrada", "n", "maquina", "pasos", "celdas", "veredicto"])
        for n in range(1, n_max + 1):
            text = "0" * n + "1" * n
            single = Simulator(m1, text)
            verdict = single.run(100000)
            writer.writerow([text, n, "M1", single.steps, len(single.tape.cells), verdict])
            multi = TwoTapeSimulator(m1p, text)
            verdict = multi.run(100000)
            cells = sum(len(tape.cells) for tape in multi.tapes)
            writer.writerow([text, n, "M1'", multi.steps, cells, verdict])