import itertools
import json
import os
import subprocess
import sys
import tempfile
import tkinter as tk
import unittest

from core.machine import load_machine
from core.multitape import TwoTapeMachine, TwoTapeSimulator, load_two_tape_machine
from core.simulator import Simulator
from ui.gui import TuringGui

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MACHINES = os.path.join(ROOT, "machines")


class RegressionTests(unittest.TestCase):
    def test_palindromes_exhaustive_up_to_length_8(self):
        machine = load_machine(os.path.join(MACHINES, "palindromes.json"))
        for length in range(0, 9):
            for chars in itertools.product("ab", repeat=length):
                text = "".join(chars)
                expected = "acepta" if text == text[::-1] else "rechaza"
                result = Simulator(machine, text).run(10000)
                self.assertEqual(result, expected, msg=f"Fallo en cadena {text!r}")

    def test_anbn_both_machines_exhaustive_up_to_length_6(self):
        single = load_machine(os.path.join(MACHINES, "anbn.json"))
        two_tape = load_two_tape_machine(os.path.join(MACHINES, "anbn_2tapes.json"))
        for length in range(0, 7):
            for chars in itertools.product("01", repeat=length):
                text = "".join(chars)
                half = length // 2
                valid = length >= 2 and length % 2 == 0 and text == ("0" * half + "1" * half)
                expected = "acepta" if valid else "rechaza"
                self.assertEqual(Simulator(single, text).run(10000), expected, msg=text)
                self.assertEqual(TwoTapeSimulator(two_tape, text).run(10000), expected, msg=text)

    def test_missing_transition_does_not_duplicate_trace(self):
        machine = load_machine(os.path.join(MACHINES, "anbn.json"))
        sim = Simulator(machine, "10")
        self.assertEqual(sim.run(100), "rechaza")
        self.assertEqual(len(sim.trace), 1)

    def test_two_tape_validation_and_zero_max_steps_on_accept(self):
        machine = TwoTapeMachine(
            states={"qaccept", "qreject"},
            tape_alphabet={"_"},
            blank="_",
            start="qaccept",
            accept={"qaccept"},
            reject={"qreject"},
            transitions=[],
        )
        self.assertEqual(TwoTapeSimulator(machine, "").run(0), "acepta")

        fd, path = tempfile.mkstemp(suffix=".json")
        os.close(fd)
        try:
            with open(path, "w", encoding="utf-8") as file:
                json.dump({
                    "states": ["q0", "qaccept", "qreject"],
                    "tape_alphabet": ["0", "_"],
                    "blank": "_",
                    "start": "q0",
                    "accept": "qaccept",
                    "reject": "qreject",
                    "transitions": [["q0", "0", "_", "q_missing", "0", "_", "S", "S"]],
                }, file)
            with self.assertRaisesRegex(ValueError, "estado inexistente"):
                load_two_tape_machine(path)
        finally:
            os.remove(path)

    def test_cli_empty_input_interactive_and_two_tape(self):
        cli_path = os.path.join(ROOT, "ui", "cli.py")

        empty_run = subprocess.run(
            [sys.executable, cli_path, "anbn.json", ""],
            cwd=ROOT,
            input="",
            text=True,
            capture_output=True,
        )
        self.assertEqual(empty_run.returncode, 0, msg=empty_run.stderr)
        self.assertIn("Resultado: rechaza", empty_run.stdout)

        interactive_run = subprocess.run(
            [sys.executable, cli_path],
            cwd=ROOT,
            input="anbn.json\n0011\n",
            text=True,
            capture_output=True,
        )
        self.assertEqual(interactive_run.returncode, 0, msg=interactive_run.stderr)
        self.assertIn("Resultado: acepta", interactive_run.stdout)

        two_tape_run = subprocess.run(
            [sys.executable, cli_path, "anbn_2tapes.json", "0011", "--trace"],
            cwd=ROOT,
            text=True,
            capture_output=True,
        )
        self.assertEqual(two_tape_run.returncode, 0, msg=two_tape_run.stderr)
        self.assertIn("Resultado: acepta", two_tape_run.stdout)
        self.assertIn("cintas=", two_tape_run.stdout)

    def test_gui_auto_resets_when_machine_or_input_changes(self):
        try:
            root = tk.Tk()
        except tk.TclError as error:
            self.skipTest(f"Tkinter no disponible en este entorno: {error}")
        root.withdraw()
        try:
            app = TuringGui(root)
            app.machine_var.set("anbn.json")
            app.input_var.set("0011")
            app.run()
            self.assertEqual(app.status_var.get(), "acepta")
            self.assertIn("qaccept", app.state_var.get())

            app.machine_var.set("palindromes.json")
            app.input_var.set("baab")
            app.run()
            self.assertEqual(app.status_var.get(), "acepta")
            self.assertIn("X", app.cinta_var.get())

            app.machine_var.set("anbn_2tapes.json")
            app.input_var.set("0011")
            app.step()
            self.assertEqual(app.simulator.steps, 1)
            self.assertIn("C1:", app.cinta_var.get())
            self.assertIn("C2:", app.cinta_var.get())
            self.assertGreater(app.trace_list.size(), 1)
            self.assertIn("Siguiente:", app.next_rule_var.get())

            app._load_example("01")
            self.assertEqual(app.input_var.get(), "01")
            self.assertEqual(app.simulator.steps, 0)
            app.speed_var.set(20)
            app.toggle_animation()
            while app._animating:
                root.update()
            self.assertEqual(app.status_var.get(), "acepta")
        finally:
            root.destroy()


if __name__ == "__main__":
    unittest.main()
