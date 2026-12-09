import os
import unittest

from core.machine import load_machine
from core.multitape import load_two_tape_machine, TwoTapeSimulator
from core.simulator import Simulator


ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MACHINES = os.path.join(ROOT, "machines")


class FullCasesTests(unittest.TestCase):
    def run_standard(self, name, text):
        machine = load_machine(os.path.join(MACHINES, name))
        simulator = Simulator(machine, text)
        return simulator.run(100000), simulator

    def test_required_table_cases(self):
        cases = [
            ("anbn.json", "01", "acepta"),
            ("anbn.json", "0011", "acepta"),
            ("anbn.json", "000111", "acepta"),
            ("anbn.json", "", "rechaza"),
            ("anbn.json", "001", "rechaza"),
            ("anbn.json", "10", "rechaza"),
            ("palindromes.json", "abba", "acepta"),
            ("palindromes.json", "aba", "acepta"),
            ("palindromes.json", "ab", "rechaza"),
            ("palindromes.json", "", "acepta"),
        ]
        for name, text, expected in cases:
            with self.subTest(name=name, text=text):
                result, _ = self.run_standard(name, text)
                self.assertEqual(result, expected)

    def test_max_steps_interrupted(self):
        machine = load_machine(os.path.join(MACHINES, "anbn.json"))
        simulator = Simulator(machine, "0011")
        result = simulator.run(3)
        self.assertEqual(result, "interrumpida")

    def test_two_tape_accepts_in_linear_steps(self):
        machine = load_two_tape_machine(os.path.join(MACHINES, "anbn_2tapes.json"))
        simulator = TwoTapeSimulator(machine, "0011")
        self.assertEqual(simulator.run(1000), "acepta")
        standard_machine = load_machine(os.path.join(MACHINES, "anbn.json"))
        standard = Simulator(standard_machine, "0011")
        standard.run(1000)
        self.assertLess(simulator.steps, standard.steps)

    def test_two_tape_matches_standard_one_to_hundred(self):
        standard_machine = load_machine(os.path.join(MACHINES, "anbn.json"))
        machine = load_two_tape_machine(os.path.join(MACHINES, "anbn_2tapes.json"))
        for n in range(1, 101):
            text = "0" * n + "1" * n
            standard = Simulator(standard_machine, text)
            standard_verdict = standard.run(100000)
            multi = TwoTapeSimulator(machine, text)
            multi_verdict = multi.run(100000)
            self.assertEqual(multi_verdict, standard_verdict)
            self.assertEqual(multi_verdict, "acepta")


if __name__ == "__main__":
    unittest.main()
