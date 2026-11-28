from .machine import TuringMachine
from .tape import Tape


class Simulator:
    def __init__(self, machine: TuringMachine, input_string="", tape=None):
        self.machine = machine
        self.input = input_string
        self.tape = tape if tape is not None else Tape(machine.blank, 0, input_string)
        self.state = machine.start
        self.steps = 0
        self.result = None
        self.trace = []
        self._record()

    def _record(self):
        self.trace.append(
            {
                "step": self.steps,
                "state": self.state,
                "tape": self.tape.snapshot(),
                "head_position": self.tape.head,
                "cells": dict(self.tape.cells),
            }
        )

    def step(self):
        if self.result is not None:
            return self.result
        if self.state in self.machine.accept_states:
            self.result = "acepta"
            return self.result
        if self.state in self.machine.reject_states:
            self.result = "rechaza"
            return self.result

        transition = self.machine.get_transition(self.state, self.tape.read())
        if transition is None:
            self.result = "rechaza"
            self._record()
            return self.result

        self.tape.write(transition.write)
        self.tape.move(transition.move)
        self.state = transition.next_state
        self.steps += 1
        self._record()

        if self.state in self.machine.accept_states:
            self.result = "acepta"
        elif self.state in self.machine.reject_states:
            self.result = "rechaza"
        return self.result

    def run(self, max_steps=10000):
        if self.result is None and self.state in self.machine.accept_states:
            self.result = "acepta"
        elif self.result is None and self.state in self.machine.reject_states:
            self.result = "rechaza"

        while self.result is None:
            if self.steps >= max_steps:
                self.result = "interrumpida"
                break
            self.step()
        return self.result

    def export_trace(self):
        return list(self.trace)