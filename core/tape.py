class Tape:
    """Cinta infinita representada por un diccionario disperso."""

    def __init__(self, blank="_", head=0, initial=None):
        self.blank = blank
        self.head = head
        self.cells = {}
        if initial is not None:
            for index, symbol in enumerate(initial):
                if symbol != blank:
                    self.cells[index] = symbol

    def read(self):
        return self.cells.get(self.head, self.blank)

    def write(self, symbol):
        if symbol == self.blank:
            self.cells.pop(self.head, None)
        else:
            self.cells[self.head] = symbol

    def move(self, direction):
        if direction == "L":
            self.head -= 1
        elif direction == "R":
            self.head += 1
        elif direction != "S":
            raise ValueError("El movimiento debe ser L, R o S")

    def copy(self):
        copied = Tape(self.blank, self.head)
        copied.cells = dict(self.cells)
        return copied

    def snapshot(self):
        positions = set(self.cells)
        positions.add(0)
        positions.add(self.head)
        low = min(positions)
        high = max(positions)
        return "".join(self.cells.get(position, self.blank) for position in range(low, high + 1))

    def used_cells(self):
        return len(self.cells)

    def __str__(self):
        return self.snapshot()