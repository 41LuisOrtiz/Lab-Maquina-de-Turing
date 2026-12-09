import os
import sys
import tkinter as tk
from tkinter import messagebox, ttk

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from core.multitape import create_simulator_from_json

MACHINE_INFO = {
    "anbn.json": (
        "Lenguaje 0^n1^n (n >= 1) en 1 cinta — Marca 0->X y 1->Y ida y vuelta.",
        ["01", "0011", "001", "10", ""],
    ),
    "anbn_2tapes.json": (
        "Lenguaje 0^n1^n (n >= 1) en 2 cintas — Copia los 0 a C2 y compara en O(n).",
        ["01", "0011", "000111", "001", ""],
    ),
    "palindromes.json": (
        "Palindromos sobre {a, b} — Compara extremos de afuera hacia adentro.",
        ["abba", "aba", "baab", "ab", ""],
    ),
    "binary_inc.json": (
        "Incrementador binario (x + 1) sobre {0, 1} — Suma 1 propagando acarreo.",
        ["0", "1", "101", "111"],
    ),
}

STATUS_STYLES = {
    "acepta": ("#166534", "#dcfce7"),
    "rechaza": ("#991b1b", "#fee2e2"),
    "interrumpida": ("#92400e", "#fef3c7"),
    "En ejecucion": ("#1e40af", "#dbeafe"),
}


def format_tape_with_head(tape):
    """Formatea la cinta marcando la posicion del cabezal entre corchetes."""
    positions = set(tape.cells)
    positions.add(0)
    positions.add(tape.head)
    low = min(positions)
    high = max(positions)
    parts = []
    for pos in range(low, high + 1):
        symbol = tape.cells.get(pos, tape.blank)
        parts.append(f"[{symbol}]" if pos == tape.head else symbol)
    return "".join(parts)


class TuringGui:
    def __init__(self, root):
        self.root = root
        self.root.title("Laboratorio de maquinas de Turing")
        self.root.geometry("860x600")
        self.root.minsize(720, 520)
        self.root.configure(bg="#f8fafc")

        style = ttk.Style()
        if "clam" in style.theme_names():
            style.theme_use("clam")
        style.configure("TFrame", background="#f8fafc")
        style.configure("Card.TLabelframe", background="#ffffff")
        style.configure("Card.TLabelframe.Label", background="#ffffff", font=("Segoe UI", 9, "bold"))
        style.configure("TLabel", background="#f8fafc", font=("Segoe UI", 10))

        self.machine_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "machines"))
        names = sorted(name for name in os.listdir(self.machine_dir) if name.endswith(".json"))

        self.machine_var = tk.StringVar(value=names[0] if names else "")
        self.input_var = tk.StringVar()
        self.max_steps_var = tk.IntVar(value=10000)
        self.speed_var = tk.IntVar(value=250)

        self.status_var = tk.StringVar(value="Listo")
        self.cinta_var = tk.StringVar(value="")
        self.state_var = tk.StringVar(value="")
        self.desc_var = tk.StringVar(value="")
        self.next_rule_var = tk.StringVar(value="")

        self.simulator = None
        self.active_config = None
        self.max_steps = 10000
        self._animating = False
        self._after_id = None
        self._last_trace_len = 0

        self._build_layout(names)
        if names:
            self.reset()

    def _build_layout(self, names):
        container = ttk.Frame(self.root, padding=12)
        container.pack(fill="both", expand=True)
        container.columnconfigure(0, weight=1)
        container.rowconfigure(4, weight=1)

        # Panel de configuracion
        config_frame = ttk.LabelFrame(container, text="Configuracion", padding=10, style="Card.TLabelframe")
        config_frame.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        config_frame.columnconfigure(1, weight=1)

        tk.Label(config_frame, text="Maquina:", bg="#ffffff", font=("Segoe UI", 10)).grid(
            row=0, column=0, sticky="w", padx=(0, 8), pady=4
        )
        combo = ttk.Combobox(config_frame, textvariable=self.machine_var, values=names, state="readonly")
        combo.grid(row=0, column=1, columnspan=3, sticky="ew", pady=4)
        combo.bind("<<ComboboxSelected>>", lambda _event: self._on_machine_changed())

        tk.Label(config_frame, textvariable=self.desc_var, bg="#ffffff", fg="#475569", font=("Segoe UI", 9)).grid(
            row=1, column=1, columnspan=3, sticky="w", pady=(0, 6)
        )

        tk.Label(config_frame, text="Entrada:", bg="#ffffff", font=("Segoe UI", 10)).grid(
            row=2, column=0, sticky="w", padx=(0, 8), pady=4
        )
        entry = ttk.Entry(config_frame, textvariable=self.input_var, font=("Consolas", 11))
        entry.grid(row=2, column=1, sticky="ew", pady=4, padx=(0, 8))
        entry.bind("<Return>", lambda _event: self.reset())

        tk.Label(config_frame, text="Max pasos:", bg="#ffffff", font=("Segoe UI", 9)).grid(
            row=2, column=2, sticky="e", padx=(4, 4)
        )
        ttk.Spinbox(config_frame, from_=1, to=1000000, increment=100, textvariable=self.max_steps_var, width=8).grid(
            row=2, column=3, sticky="e"
        )

        self.examples_frame = tk.Frame(config_frame, bg="#ffffff")
        self.examples_frame.grid(row=3, column=0, columnspan=4, sticky="w", pady=(6, 0))

        # Panel de cinta visual
        tape_frame = ttk.LabelFrame(container, text="Cinta y cabezal", padding=8, style="Card.TLabelframe")
        tape_frame.grid(row=1, column=0, sticky="ew", pady=(0, 8))
        tape_frame.columnconfigure(0, weight=1)

        self.tape_canvas = tk.Canvas(tape_frame, height=145, bg="#ffffff", highlightthickness=0)
        self.tape_canvas.grid(row=0, column=0, sticky="ew")
        self.tape_canvas.bind("<Configure>", lambda _event: self._draw_tapes())

        # Barra de estado y regla siguiente
        status_bar = tk.Frame(container, bg="#ffffff", bd=1, relief="solid", padx=10, pady=8)
        status_bar.grid(row=2, column=0, sticky="ew", pady=(0, 8))
        status_bar.columnconfigure(0, weight=1)

        tk.Label(status_bar, textvariable=self.state_var, bg="#ffffff", fg="#0f172a", font=("Segoe UI", 10, "bold")).grid(
            row=0, column=0, sticky="w"
        )
        self.status_badge = tk.Label(
            status_bar, textvariable=self.status_var, font=("Segoe UI", 10, "bold"), padx=10, pady=2
        )
        self.status_badge.grid(row=0, column=1, sticky="e")

        tk.Label(status_bar, textvariable=self.next_rule_var, bg="#ffffff", fg="#475569", font=("Consolas", 9)).grid(
            row=1, column=0, columnspan=2, sticky="w", pady=(4, 0)
        )

        # Controles de ejecucion
        controls = ttk.Frame(container)
        controls.grid(row=3, column=0, sticky="ew", pady=(0, 8))

        ttk.Button(controls, text="Paso", command=self.step).pack(side="left", padx=(0, 6))
        self.anim_button = ttk.Button(controls, text="Animar", command=self.toggle_animation)
        self.anim_button.pack(side="left", padx=(0, 6))
        ttk.Button(controls, text="Ejecutar rapido", command=self.run).pack(side="left", padx=(0, 6))
        ttk.Button(controls, text="Reiniciar", command=self.reset).pack(side="left", padx=(0, 14))

        ttk.Label(controls, text="Velocidad (ms):").pack(side="left")
        ttk.Scale(
            controls, from_=40, to=900, variable=self.speed_var, orient="horizontal", length=140
        ).pack(side="left", padx=(6, 0))

        # Traza paso a paso
        trace_frame = ttk.LabelFrame(container, text="Traza paso a paso", padding=6, style="Card.TLabelframe")
        trace_frame.grid(row=4, column=0, sticky="nsew")
        trace_frame.columnconfigure(0, weight=1)
        trace_frame.rowconfigure(0, weight=1)

        self.trace_list = tk.Listbox(trace_frame, font=("Consolas", 9), activestyle="none", bd=0)
        self.trace_list.grid(row=0, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(trace_frame, orient="vertical", command=self.trace_list.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.trace_list.configure(yscrollcommand=scrollbar.set)

    def _on_machine_changed(self):
        self._refresh_machine_meta()
        self.reset()

    def _refresh_machine_meta(self):
        name = self.machine_var.get()
        desc, examples = MACHINE_INFO.get(
            name, ("Maquina personalizada cargada desde machines/.", ["01", "abba", ""])
        )
        self.desc_var.set(desc)
        for child in self.examples_frame.winfo_children():
            child.destroy()
        tk.Label(self.examples_frame, text="Ejemplos:", bg="#ffffff", fg="#475569", font=("Segoe UI", 9)).pack(
            side="left", padx=(0, 6)
        )
        for sample in examples:
            label = "(vacia)" if sample == "" else sample
            ttk.Button(
                self.examples_frame,
                text=label,
                command=lambda text=sample: self._load_example(text),
            ).pack(side="left", padx=(0, 4))

    def _load_example(self, text):
        self.input_var.set(text)
        self.reset()

    def _current_config(self):
        return (self.machine_var.get(), self.input_var.get())

    def _ensure_synced(self):
        if self.simulator is None or self.active_config != self._current_config():
            self.reset()

    def _stop_animation(self):
        self._animating = False
        if self._after_id is not None:
            self.root.after_cancel(self._after_id)
            self._after_id = None
        if hasattr(self, "anim_button"):
            self.anim_button.configure(text="Animar")

    def _get_max_steps(self):
        try:
            value = int(self.max_steps_var.get())
            return max(1, value)
        except (tk.TclError, ValueError):
            return self.max_steps

    def reset(self):
        self._stop_animation()
        self._refresh_machine_meta()
        try:
            path = os.path.join(self.machine_dir, self.machine_var.get())
            self.simulator = create_simulator_from_json(path, self.input_var.get())
            self.active_config = self._current_config()
            self.trace_list.delete(0, tk.END)
            self._last_trace_len = 0
            self.update_view()
        except Exception as error:
            self.simulator = None
            self.active_config = None
            messagebox.showerror("Error", str(error))

    def _describe_next_transition(self):
        sim = self.simulator
        if sim is None:
            return ""
        if sim.result is not None:
            return f"Ejecucion finalizada ({sim.result})."
        if hasattr(sim, "tapes"):
            reads = tuple(tape.read() for tape in sim.tapes)
            tr = sim.machine.get_transition(sim.state, reads)
            if tr is None:
                return f"Siguiente: sin transicion para ({sim.state}, {reads}) -> rechaza"
            return f"Siguiente: ({tr.state}, {tr.reads}) -> ({tr.next_state}, {tr.writes}, {tr.moves})"
        read = sim.tape.read()
        tr = sim.machine.get_transition(sim.state, read)
        if tr is None:
            return f"Siguiente: sin transicion para ({sim.state}, {read!r}) -> rechaza"
        return f"Siguiente: ({tr.state}, {tr.read}) -> ({tr.next_state}, {tr.write}, {tr.move})"

    def _draw_tapes(self):
        canvas = self.tape_canvas
        canvas.delete("all")
        if self.simulator is None:
            return

        tapes = self.simulator.tapes if hasattr(self.simulator, "tapes") else [self.simulator.tape]
        width = canvas.winfo_width()
        if width <= 1:
            width = 760
        cell_w = 42
        cell_h = 38
        visible_half = max(6, (width // cell_w - 1) // 2)
        row_height = 78 if len(tapes) > 1 else 120
        canvas.configure(height=max(130, len(tapes) * row_height + 16))

        for idx, tape in enumerate(tapes):
            y_top = 24 + idx * row_height
            if len(tapes) > 1:
                canvas.create_text(14, y_top + cell_h // 2, text=f"C{idx + 1}", anchor="w", font=("Segoe UI", 10, "bold"), fill="#334155")
            start_x = width // 2 - visible_half * cell_w - cell_w // 2
            for offset in range(-visible_half, visible_half + 1):
                pos = tape.head + offset
                x0 = start_x + (offset + visible_half) * cell_w
                x1 = x0 + cell_w
                y0 = y_top
                y1 = y0 + cell_h
                is_head = offset == 0
                fill = "#dbeafe" if is_head else "#f8fafc"
                outline = "#2563eb" if is_head else "#cbd5e1"
                border_w = 2 if is_head else 1
                canvas.create_rectangle(x0, y0, x1, y1, fill=fill, outline=outline, width=border_w)
                symbol = tape.cells.get(pos, tape.blank)
                canvas.create_text(
                    (x0 + x1) // 2,
                    (y0 + y1) // 2,
                    text=symbol,
                    font=("Consolas", 14, "bold" if is_head else "normal"),
                    fill="#1e3a8a" if is_head else "#0f172a",
                )
                canvas.create_text(
                    (x0 + x1) // 2,
                    y1 + 10,
                    text=str(pos),
                    font=("Segoe UI", 7),
                    fill="#64748b",
                )
                if is_head:
                    canvas.create_text(
                        (x0 + x1) // 2,
                        y0 - 11,
                        text="▼",
                        font=("Segoe UI", 10, "bold"),
                        fill="#2563eb",
                    )

    def _sync_trace_list(self):
        trace = self.simulator.trace
        if len(trace) < self._last_trace_len:
            self.trace_list.delete(0, tk.END)
            self._last_trace_len = 0
        for entry in trace[self._last_trace_len:]:
            if "tapes" in entry:
                line = (
                    f"Paso {entry['step']:>4} | estado={entry['state']:<10} | "
                    f"cintas={entry['tapes']} | cabezas={entry['head_positions']}"
                )
            else:
                line = (
                    f"Paso {entry['step']:>4} | estado={entry['state']:<10} | "
                    f"cinta={entry['tape']} | cabezal={entry['head_position']}"
                )
            self.trace_list.insert(tk.END, line)
        self._last_trace_len = len(trace)
        if self._last_trace_len > 0:
            self.trace_list.see(tk.END)

    def update_view(self):
        if self.simulator is None:
            return
        if hasattr(self.simulator, "tapes"):
            self.cinta_var.set("\n".join(
                f"C{idx}: {format_tape_with_head(tape)}"
                for idx, tape in enumerate(self.simulator.tapes, start=1)
            ))
            heads = [tape.head for tape in self.simulator.tapes]
            self.state_var.set("Estado: %s | Cabezales: %s | Pasos: %d" % (
                self.simulator.state, heads, self.simulator.steps
            ))
        else:
            self.cinta_var.set(format_tape_with_head(self.simulator.tape))
            self.state_var.set("Estado: %s | Cabezal: %d | Pasos: %d" % (
                self.simulator.state, self.simulator.tape.head, self.simulator.steps
            ))

        status = self.simulator.result or "En ejecucion"
        self.status_var.set(status)
        fg, bg = STATUS_STYLES.get(status, ("#334155", "#e2e8f0"))
        self.status_badge.configure(fg=fg, bg=bg)
        self.next_rule_var.set(self._describe_next_transition())
        self._draw_tapes()
        self._sync_trace_list()

    def step(self):
        self._ensure_synced()
        if self.simulator is not None:
            self.simulator.step()
            self.update_view()

    def run(self):
        self._stop_animation()
        self._ensure_synced()
        if self.simulator is not None:
            self.simulator.run(self._get_max_steps())
            self.update_view()

    def toggle_animation(self):
        if self._animating:
            self._stop_animation()
            return
        self._ensure_synced()
        if self.simulator is None:
            return
        self._animating = True
        self.anim_button.configure(text="Pausar")
        self._animate_tick()

    def _animate_tick(self):
        if not self._animating or self.simulator is None:
            return
        limit = self._get_max_steps()
        if self.simulator.result is None and self.simulator.steps >= limit:
            self.simulator.result = "interrumpida"
            self.update_view()
            self._stop_animation()
            return
        self.simulator.step()
        self.update_view()
        if self.simulator.result is not None:
            self._stop_animation()
            return
        delay = max(20, int(self.speed_var.get()))
        self._after_id = self.root.after(delay, self._animate_tick)


def main():
    window = tk.Tk()
    TuringGui(window)
    window.mainloop()


if __name__ == "__main__":
    main()
