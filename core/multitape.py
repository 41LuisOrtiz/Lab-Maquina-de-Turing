import json

from dataclasses import dataclass

from .tape import Tape


@dataclass(frozen=True)
class MultiTapeTransition:
    state: str
    reads: tuple
    next_state: str
    writes: tuple
    moves: tuple


class TwoTapeMachine:
    def __init__(self, states, tape_alphabet, blank, start, accept, reject, transitions):
        self.states = set(states)
        self.tape_alphabet = set(tape_alphabet)
        self.blank = blank
        self.start = start
        self.accept_states = set(accept)
        self.reject_states = set(reject)
        self.transitions = {}
        for transition in transitions:
            key = (transition.state, *transition.reads)
            self.transitions[key] = transition

    def get_transition(self, state, reads):
        return self.transitions.get((state, *reads))


class TwoTapeSimulator:
    def __init__(self, machine, input_string="", tape1=None, tape2=None):
        self.machine = machine
        self.tapes = [
            tape1 if tape1 is not None else Tape(machine.blank, 0, input_string),
            tape2 if tape2 is not None else Tape(machine.blank, 0),
        ]
        self.state = machine.start
        self.steps = 0
        self.result = None
        self.trace = []
        self._record()

    def _record(self):
        self.trace.append({
            "step": self.steps,
            "state": self.state,
            "tapes": [tape.snapshot() for tape in self.tapes],
            "head_positions": [tape.head for tape in self.tapes],
        })

    def step(self):
        if self.result is not None:
            return self.result
        if self.state in self.machine.accept_states:
            self.result = "acepta"
        elif self.state in self.machine.reject_states:
            self.result = "rechaza"
        else:
            reads = tuple(tape.read() for tape in self.tapes)
            transition = self.machine.get_transition(self.state, reads)
            if transition is None:
                self.result = "rechaza"
                self._record()
            else:
                for tape, symbol in zip(self.tapes, transition.writes):
                    tape.write(symbol)
                for tape, move in zip(self.tapes, transition.moves):
                    tape.move(move)
                self.state = transition.next_state
                self.steps += 1
                self._record()
                if self.state in self.machine.accept_states:
                    self.result = "acepta"
                elif self.state in self.machine.reject_states:
                    self.result = "rechaza"
        return self.result

    def run(self, max_steps=10000):
        while self.result is None:
            if self.steps >= max_steps:
                self.result = "interrumpida"
                break
            self.step()
        return self.result


def load_two_tape_machine(path):
    with open(path, "r", encoding="utf-8") as file:
        data = json.load(file)
    required = {"states", "tape_alphabet", "blank", "start", "accept", "reject", "transitions"}
    missing = required.difference(data)
    if missing:
        raise ValueError("Faltan campos en el JSON: %s" % ", ".join(sorted(missing)))
    transitions = []
    for raw in data["transitions"]:
        if len(raw) != 8:
            raise ValueError("Una transicion de 2 cintas debe tener 8 elementos")
        state, read1, read2, next_state, write1, write2, move1, move2 = raw
        if move1 not in {"L", "R", "S"} or move2 not in {"L", "R", "S"}:
            raise ValueError("Movimiento invalido en transicion de 2 cintas")
        transitions.append(MultiTapeTransition(
            state, (read1, read2), next_state, (write1, write2), (move1, move2)
        ))
    accept = set(data["accept"]) if isinstance(data["accept"], list) else {data["accept"]}
    reject = set(data["reject"]) if isinstance(data["reject"], list) else {data["reject"]}
    return TwoTapeMachine(
        data["states"], data["tape_alphabet"], data["blank"], data["start"],
        accept, reject, transitions
    )