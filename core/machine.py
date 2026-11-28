from dataclasses import dataclass
import json


@dataclass(frozen=True)
class Transition:
    state: str
    read: str
    next_state: str
    write: str
    move: str

    def as_tuple(self):
        return (self.state, self.read, self.next_state, self.write, self.move)


class TuringMachine:
    def __init__(
        self,
        states,
        input_alphabet,
        tape_alphabet,
        blank,
        start,
        accept,
        reject,
        transitions,
    ):
        self.states = set(states)
        self.input_alphabet = set(input_alphabet)
        self.tape_alphabet = set(tape_alphabet)
        self.blank = blank
        self.start = start
        self.accept = set(accept if isinstance(accept, (set, list, tuple)) else [accept])
        self.reject = set(reject if isinstance(reject, (set, list, tuple)) else [reject])
        self.accept_states = self.accept
        self.reject_states = self.reject
        self.transitions = {}
        for transition in transitions:
            if isinstance(transition, Transition):
                item = transition
            else:
                item = Transition(*transition)
            if item.move not in {"L", "R", "S"}:
                raise ValueError("Movimiento invalido: %s" % item.move)
            key = (item.state, item.read)
            if key in self.transitions:
                raise ValueError("Transicion duplicada para %s" % (key,))
            self.transitions[key] = item

    def get_transition(self, state, symbol):
        return self.transitions.get((state, symbol))


def load_machine(path):
    with open(path, "r", encoding="utf-8") as file:
        data = json.load(file)

    required = {
        "states",
        "input_alphabet",
        "tape_alphabet",
        "blank",
        "start",
        "accept",
        "reject",
        "transitions",
    }
    missing = required.difference(data)
    if missing:
        raise ValueError("Faltan campos en el JSON: %s" % ", ".join(sorted(missing)))

    states = set(data["states"])
    input_alphabet = set(data["input_alphabet"])
    tape_alphabet = set(data["tape_alphabet"])
    blank = data["blank"]

    if blank not in tape_alphabet:
        raise ValueError("El simbolo blanco debe estar en tape_alphabet")
    if blank in input_alphabet:
        raise ValueError("El simbolo blanco no puede pertenecer a input_alphabet")
    if not data["start"] in states:
        raise ValueError("El estado inicial no existe")

    accepts = set(data["accept"]) if isinstance(data["accept"], list) else {data["accept"]}
    rejects = set(data["reject"]) if isinstance(data["reject"], list) else {data["reject"]}
    if not accepts or not accepts.issubset(states):
        raise ValueError("Los estados de aceptacion no existen")
    if not rejects or not rejects.issubset(states):
        raise ValueError("Los estados de rechazo no existen")
    if not input_alphabet.issubset(tape_alphabet):
        raise ValueError("input_alphabet debe estar contenido en tape_alphabet")

    transitions = []
    for index, raw in enumerate(data["transitions"]):
        if not isinstance(raw, list) or len(raw) != 5:
            raise ValueError("Transicion %d debe tener 5 elementos" % index)
        state, read, next_state, write, move = raw
        if state not in states or next_state not in states:
            raise ValueError("Transicion %d usa un estado inexistente" % index)
        if read not in tape_alphabet or write not in tape_alphabet:
            raise ValueError("Transicion %d usa un simbolo inexistente" % index)
        if move not in {"L", "R", "S"}:
            raise ValueError("Transicion %d usa un movimiento invalido" % index)
        transitions.append(Transition(state, read, next_state, write, move))

    return TuringMachine(
        states,
        input_alphabet,
        tape_alphabet,
        blank,
        data["start"],
        accepts,
        rejects,
        transitions,
    )