import unittest

from core.machine import Transition, TuringMachine
from core.simulator import Simulator
from core.tape import Tape


class CorePhase1Tests(unittest.TestCase):
    def make_machine(self, transitions):
        return TuringMachine(
            states={"q0", "qaccept", "qreject"},
            input_alphabet={"a"},
            tape_alphabet={"a", "_"},
            blank="_",
            start="q0",
            accept="qaccept",
            reject="qreject",
            transitions=transitions,
        )

    def test_accepts(self):
        machine = self.make_machine([Transition("q0", "a", "qaccept", "_", "R")])
        result = Simulator(machine, "a").run(10)
        self.assertEqual(result, "acepta")

    def test_missing_transition_rejects(self):
        machine = self.make_machine([])
        result = Simulator(machine, "a").run(10)
        self.assertEqual(result, "rechaza")

    def test_step_limit_interrupts(self):
        machine = self.make_machine([Transition("q0", "a", "q0", "a", "S")])
        result = Simulator(machine, "a").run(3)
        self.assertEqual(result, "interrumpida")

    def test_trace_contains_configuration(self):
        simulator = Simulator(
            self.make_machine([Transition("q0", "a", "qaccept", "a", "S")]),
            "a",
        )
        simulator.run(10)
        self.assertTrue(simulator.trace)
        for configuration in simulator.trace:
            self.assertIn("step", configuration)
            self.assertIn("state", configuration)
            self.assertIn("tape", configuration)
            self.assertIn("head_position", configuration)

    def test_sparse_tape_and_movement(self):
        tape = Tape("_", 2, "ab")
        tape.move("L")
        tape.write("X")
        tape.move("R")
        tape.move("R")
        tape.write("Y")
        self.assertEqual(tape.read(), "Y")
        tape.move("L")
        tape.move("L")
        self.assertEqual(tape.read(), "X")


if __name__ == "__main__":
    unittest.main()
