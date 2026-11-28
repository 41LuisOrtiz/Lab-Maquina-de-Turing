import os
import tempfile
import unittest

from core.machine import load_machine
from core.simulator import Simulator


ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MACHINES = os.path.join(ROOT, "machines")


class MachinesPhase2Tests(unittest.TestCase):
    def run_machine(self, name, text, max_steps=10000):
        machine = load_machine(os.path.join(MACHINES, name))
        simulator = Simulator(machine, text)
        return simulator.run(max_steps), simulator

    def test_anbn_accept_reject(self):
        for text in ("01", "0011", "000111"):
            self.assertEqual(self.run_machine("anbn.json", text)[0], "acepta")
        for text in ("", "001", "10"):
            self.assertEqual(self.run_machine("anbn.json", text)[0], "rechaza")

    def test_palindromes(self):
        for text in ("abba", "aba", ""):
            self.assertEqual(self.run_machine("palindromes.json", text)[0], "acepta")
        self.assertEqual(self.run_machine("palindromes.json", "ab")[0], "rechaza")

    def test_binary_increment(self):
        result, _ = self.run_machine("binary_inc.json", "101")
        self.assertEqual(result, "acepta")

    def test_loop_is_interrupted(self):
        result, _ = self.run_machine("loop.json", "a", max_steps=25)
        self.assertEqual(result, "interrumpida")

    def test_invalid_json_is_clear(self):
        fd, path = tempfile.mkstemp(suffix=".json")
        os.close(fd)
        try:
            with open(path, "w", encoding="utf-8") as file:
                file.write('{"states": ["q0"]}')
            with self.assertRaisesRegex(ValueError, "Faltan campos"):
                load_machine(path)
        finally:
            os.remove(path)


if __name__ == "__main__":
    unittest.main()
