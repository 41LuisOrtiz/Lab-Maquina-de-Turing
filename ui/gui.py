import os
import sys
import tkinter as tk
from tkinter import messagebox, ttk

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from core.machine import load_machine
from core.simulator import Simulator


class TuringGui:
    def __init__(self, root):
        self.root = root
        self.root.title("Laboratorio de maquinas de Turing")
        self.root.geometry("760x360")
        self.root.resizable(True, False)

        machine_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "machines"))
        names = sorted(name for name in os.listdir(machine_dir) if name.endswith(".json") and "2tapes" not in name)

        ttk.Label(self.root, text="Maquina").grid(row=0, column=0, padx=8, pady=8, sticky="w")
        self.machine_var = tk.StringVar(value=names[0] if names else "")
        ttk.Combobox(self.root, textvariable=self.machine_var, values=names, state="readonly").grid(
            row=0, column=1, columnspan=2, sticky="ew", padx=8
        )
        ttk.Label(self.root, text="Entrada").grid(row=1, column=0, padx=8, sticky="w")
        self.input_var = tk.StringVar()
        ttk.Entry(self.root, textvariable=self.input_var).grid(row=1, column=1, columnspan=2, sticky="ew", padx=8)

        self.status_var = tk.StringVar(value="Listo")
        self.cinta_var = tk.StringVar(value="")
        self.state_var = tk.StringVar(value="")
        ttk.Label(self.root, textvariable=self.cinta_var, font=("Consolas", 16)).grid(
            row=2, column=0, columnspan=3, pady=12
        )
        ttk.Label(self.root, textvariable=self.state_var).grid(row=3, column=0, columnspan=3)
        ttk.Label(self.root, textvariable=self.status_var).grid(row=4, column=0, columnspan=3)

        ttk.Button(self.root, text="Paso", command=self.step).grid(row=5, column=0, padx=8, pady=12)
        ttk.Button(self.root, text="Ejecutar", command=self.run).grid(row=5, column=1, padx=8)
        ttk.Button(self.root, text="Reiniciar", command=self.reset).grid(row=5, column=2, padx=8)
        self.root.columnconfigure(1, weight=1)
        self.simulator = None
        self.max_steps = 10000

    def reset(self):
        try:
            machine_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "machines"))
            machine = load_machine(os.path.join(machine_dir, self.machine_var.get()))
            self.simulator = Simulator(machine, self.input_var.get())
            self.update_view()
        except Exception as error:
            messagebox.showerror("Error", str(error))

    def update_view(self):
        if self.simulator is None:
            return
        self.cinta_var.set(self.simulator.tape.snapshot())
        self.state_var.set("Estado: %s | Cabezal: %d | Pasos: %d" % (
            self.simulator.state, self.simulator.tape.head, self.simulator.steps
        ))
        self.status_var.set(self.simulator.result or "En ejecucion")

    def step(self):
        if self.simulator is None:
            self.reset()
        if self.simulator is not None:
            self.simulator.step()
            self.update_view()

    def run(self):
        if self.simulator is None:
            self.reset()
        if self.simulator is not None:
            self.simulator.run(self.max_steps)
            self.update_view()


def main():
    window = tk.Tk()
    TuringGui(window)
    window.mainloop()


if __name__ == "__main__":
    main()