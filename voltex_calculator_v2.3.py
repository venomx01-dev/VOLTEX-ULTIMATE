"""VOLTEX ULTIMATE Scientific Calculator V2.3

A separate V2 implementation. The original V1 file is intentionally untouched.
Python 3.9+; Tkinter is included with most desktop Python installations.
"""
from __future__ import annotations

import ast
import csv
import json
import math
import operator
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from pathlib import Path
from datetime import datetime

APP_NAME = "VOLTEX ULTIMATE"
VERSION = "2.3"
DATA_DIR = Path.home() / ".voltex_ultimate"
HISTORY_FILE = DATA_DIR / "history.json"
MAX_EXPR_LENGTH = 300
MAX_AST_NODES = 120
MAX_RESULT = 10 ** 100

THEMES = {
    "Neon Dark": {"bg": "#0B1118", "panel": "#151F2B", "button": "#233343", "accent": "#00E5CC", "fg": "#FFFFFF", "muted": "#9FB3C8", "danger": "#E74C5B"},
    "Midnight Blue": {"bg": "#081426", "panel": "#10243D", "button": "#1B3657", "accent": "#55B8FF", "fg": "#F2F7FF", "muted": "#A7BCD4", "danger": "#FF667A"},
    "Light": {"bg": "#EAF0F6", "panel": "#FFFFFF", "button": "#D8E3EE", "accent": "#007F86", "fg": "#172534", "muted": "#536779", "danger": "#C9364A"},
}

BIN_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
           ast.Div: operator.truediv, ast.Mod: operator.mod, ast.Pow: operator.pow}
UNARY_OPS = {ast.UAdd: operator.pos, ast.USub: operator.neg}


def checked(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("Invalid numeric result")
    if isinstance(value, int) and value.bit_length() > 340:
        raise ValueError("Result too large")
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError("Result is not finite")
    if abs(value) > MAX_RESULT:
        raise ValueError("Result too large")
    return value


class SafeEvaluator:
    """AST allow-list evaluator; never evaluates arbitrary Python code."""
    def __init__(self, angle_mode="DEG"):
        self.angle_mode = angle_mode

    def trig_input(self, x):
        return math.radians(x) if self.angle_mode == "DEG" else x

    def evaluate(self, expression):
        expression = expression.strip()
        if not expression or len(expression) > MAX_EXPR_LENGTH:
            raise ValueError("Enter an expression under 300 characters")
        try:
            tree = ast.parse(expression, mode="eval")
        except (SyntaxError, ValueError) as exc:
            raise ValueError("Invalid expression syntax") from exc
        nodes = list(ast.walk(tree))
        if len(nodes) > MAX_AST_NODES:
            raise ValueError("Expression too complex")
        if any(isinstance(n, ast.Call) and (n.keywords or len(n.args) > 2) for n in nodes):
            raise ValueError("Invalid function arguments")
        return checked(self._node(tree))

    def _node(self, node):
        if isinstance(node, ast.Expression):
            return self._node(node.body)
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return checked(node.value)
        if isinstance(node, ast.Name):
            constants = {"pi": math.pi, "e": math.e, "tau": math.tau}
            if node.id not in constants:
                raise ValueError("Unknown constant: " + node.id)
            return constants[node.id]
        if isinstance(node, ast.BinOp) and type(node.op) in BIN_OPS:
            left, right = self._node(node.left), self._node(node.right)
            if isinstance(node.op, ast.Pow):
                if abs(right) > 100 or (abs(left) > 10**10 and abs(right) > 1):
                    raise ValueError("Power limit exceeded")
            return checked(BIN_OPS[type(node.op)](left, right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in UNARY_OPS:
            return checked(UNARY_OPS[type(node.op)](self._node(node.operand)))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            name = node.func.id
            args = [self._node(arg) for arg in node.args]
            unary = {
                "sqrt": math.sqrt, "log": math.log10, "ln": math.log,
                "abs": abs, "floor": math.floor, "ceil": math.ceil,
                "exp": math.exp, "sinh": math.sinh, "cosh": math.cosh,
                "tanh": math.tanh,
            }
            trig = {"sin": math.sin, "cos": math.cos, "tan": math.tan}
            inverse = {"asin": math.asin, "acos": math.acos, "atan": math.atan}
            if name == "log" and len(args) == 2:
                return checked(math.log(args[0], args[1]))
            if name in unary:
                if len(args) != 1: raise ValueError(f"{name}() needs one argument")
                if name == "sinh" or name == "cosh":
                    if abs(args[0]) > 700: raise ValueError("Hyperbolic input too large")
                if name == "exp" and args[0] > 230: raise ValueError("Exponent too large")
                return checked(unary[name](args[0]))
            if name in trig:
                if len(args) != 1: raise ValueError(f"{name}() needs one argument")
                x = self.trig_input(args[0])
                if name == "tan" and abs(math.cos(x)) < 1e-12:
                    raise ValueError("tan() undefined at this angle")
                return checked(trig[name](x))
            if name in inverse:
                if len(args) != 1: raise ValueError(f"{name}() needs one argument")
                result = inverse[name](args[0])
                return checked(math.degrees(result) if self.angle_mode == "DEG" else result)
            if name in ("asinh", "acosh", "atanh"):
                if len(args) != 1: raise ValueError(f"{name}() needs one argument")
                return checked(getattr(math, name)(args[0]))
            if name in ("ncr", "npr"):
                if len(args) != 2: raise ValueError(f"{name}() needs two arguments")
                n, r = args
                if any(not float(v).is_integer() for v in (n, r)) or n < 0 or r < 0 or r > n or n > 500:
                    raise ValueError("n and r must be integers with 0 <= r <= n <= 500")
                n, r = int(n), int(r)
                return checked(math.comb(n, r) if name == "ncr" else math.perm(n, r))
            if name == "factorial":
                if len(args) != 1 or not float(args[0]).is_integer() or not 0 <= args[0] <= 170:
                    raise ValueError("factorial() accepts integers from 0 to 170")
                return checked(math.factorial(int(args[0])))
            raise ValueError("Unsupported function: " + name)
        raise ValueError("Unsupported expression element")


class VoltexApp:
    def __init__(self, root):
        self.root = root
        self.root.title(f"{APP_NAME} V{VERSION}")
        self.root.geometry("980x820")
        self.root.minsize(700, 660)
        self.theme_name = "Neon Dark"
        self.colors = THEMES[self.theme_name]
        self.angle_mode = "DEG"
        self.evaluator = SafeEvaluator(self.angle_mode)
        self.memory = 0.0
        self.history = self.load_history()
        self.expression = tk.StringVar()
        self.status = tk.StringVar(value="VOLTEX | SYSTEM READY")
        self.memory_label = tk.StringVar(value="M: 0")
        self.live_preview = tk.StringVar(value="LIVE PREVIEW  |  Enter an expression")
        self.precision = tk.IntVar(value=10)
        self.history_search = tk.StringVar()
        self.visible_history = []
        self._build_ui()
        self.expression.trace_add("write", self.update_live_preview)
        self._refresh_history()
        self.root.bind("<Return>", lambda _e: self.solve())
        self.root.bind("<KP_Enter>", lambda _e: self.solve())
        self.root.bind("<Escape>", lambda _e: self.clear())
        self.root.bind("<Control-l>", lambda _e: self.clear())
        self.root.bind("<Control-c>", lambda _e: self.copy_result())
        self.root.bind("<Control-h>", lambda _e: self.show_history_page())
        self.root.bind("<Control-e>", lambda _e: self.export_history())

    def load_history(self):
        try:
            DATA_DIR.mkdir(parents=True, exist_ok=True)
            data = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
            return data if isinstance(data, list) else []
        except (OSError, json.JSONDecodeError):
            return []

    def save_history(self):
        try:
            DATA_DIR.mkdir(parents=True, exist_ok=True)
            HISTORY_FILE.write_text(json.dumps(self.history[-500:], ensure_ascii=False, indent=2), encoding="utf-8")
        except OSError as exc:
            self.status.set(f"HISTORY SAVE ERROR: {exc}")

    def _build_ui(self):
        c = self.colors
        self.root.configure(bg=c["bg"])
        self.root.option_add("*Font", ("Arial", 11))
        header = tk.Frame(self.root, bg=c["bg"])
        header.pack(fill="x", padx=18, pady=(12, 4))
        tk.Label(header, text="VOLTEX", font=("Arial", 32, "bold"), bg=c["bg"], fg=c["accent"]).pack(side="left")
        tk.Label(header, text="ULTIMATE SCIENTIFIC CALCULATOR  ·  V2.3", font=("Arial", 11, "bold"), bg=c["bg"], fg=c["fg"]).pack(side="left", padx=14, pady=(12, 0))

        self.theme_var = tk.StringVar(value=self.theme_name)
        theme_box = ttk.Combobox(header, textvariable=self.theme_var, values=list(THEMES), state="readonly", width=15)
        theme_box.pack(side="right", pady=8)
        theme_box.bind("<<ComboboxSelected>>", lambda _e: self.change_theme())
        tk.Label(header, text="DECIMALS", bg=c["bg"], fg=c["muted"]).pack(side="right", padx=(10, 3))
        precision_box = ttk.Combobox(header, textvariable=self.precision, values=[2, 4, 6, 8, 10, 12, 15], state="readonly", width=3)
        precision_box.pack(side="right", pady=8)
        precision_box.bind("<<ComboboxSelected>>", lambda _e: self.update_live_preview())

        # The three-dot menu keeps secondary panels out of the main calculator view.
        self.more_button = tk.Menubutton(header, text="⋮", font=("Arial", 24, "bold"),
                                         bg=c["button"], fg=c["accent"], activebackground=c["accent"],
                                         activeforeground=c["bg"], relief="flat", padx=12, pady=2)
        self.more_menu = tk.Menu(self.more_button, tearoff=0)
        self.more_menu.add_command(label="History", command=self.show_history_page)
        self.more_menu.add_command(label="SCI", command=self.toggle_scientific)
        self.more_button.configure(menu=self.more_menu)
        self.more_button.pack(side="right", padx=(8, 0), pady=5)

        self.display = tk.Entry(self.root, textvariable=self.expression, font=("Arial", 29), bg=c["panel"], fg=c["fg"], insertbackground=c["accent"], relief="flat", justify="right", bd=12)
        self.display.pack(fill="x", padx=18, pady=10, ipady=12)
        tk.Label(self.root, textvariable=self.live_preview, bg=c["panel"], fg=c["accent"],
                 font=("Arial", 12, "bold"), anchor="e", padx=14, pady=7).pack(fill="x", padx=18, pady=(0, 6))
        tk.Label(self.root, textvariable=self.status, bg=c["bg"], fg=c["accent"], anchor="w").pack(fill="x", padx=20)
        tk.Label(self.root, textvariable=self.memory_label, bg=c["bg"], fg=c["muted"], anchor="e").pack(fill="x", padx=20)

        self.content = tk.Frame(self.root, bg=c["bg"])
        self.content.pack(fill="both", expand=True, padx=15, pady=10)
        self.calculator_page = tk.Frame(self.content, bg=c["bg"])
        self.calculator_page.pack(fill="both", expand=True)
        self.button_area = tk.Frame(self.calculator_page, bg=c["bg"])
        self.button_area.pack(fill="both", expand=True)
        self.scientific_visible = False
        self._build_buttons()

        tools = tk.Frame(self.calculator_page, bg=c["bg"])
        tools.pack(fill="x", pady=(8, 0))
        for label, command in [("UNIT CONVERTER", self.open_converter), ("GRAPH", self.open_graph)]:
            tk.Button(tools, text=label, command=command, bg=c["button"], fg=c["accent"], relief="flat", padx=12, pady=8).pack(side="left", padx=(0, 8))

        self.history_page = tk.Frame(self.content, bg=c["bg"])
        history_header = tk.Frame(self.history_page, bg=c["bg"])
        history_header.pack(fill="x", pady=(0, 10))
        tk.Button(history_header, text="← BACK", command=self.show_calculator_page,
                  bg=c["button"], fg=c["accent"], relief="flat", padx=14, pady=8).pack(side="left")
        tk.Label(history_header, text="CALCULATION HISTORY", bg=c["bg"], fg=c["accent"],
                 font=("Arial", 18, "bold")).pack(side="left", padx=18)
        history_tools = tk.Frame(self.history_page, bg=c["bg"])
        history_tools.pack(fill="x", pady=(0, 8))
        search_entry = tk.Entry(history_tools, textvariable=self.history_search, bg=c["panel"], fg=c["fg"], insertbackground=c["accent"], relief="flat")
        search_entry.pack(side="left", fill="x", expand=True, ipady=8, padx=(0, 8))
        search_entry.insert(0, "")
        tk.Button(history_tools, text="EXPORT CSV", command=self.export_history, bg=c["button"], fg=c["accent"], relief="flat", padx=12, pady=7).pack(side="right")
        self.history_search.trace_add("write", lambda *_: self._refresh_history())
        history_body = tk.Frame(self.history_page, bg=c["panel"])
        history_body.pack(fill="both", expand=True)
        self.history_list = tk.Listbox(history_body, bg=c["panel"], fg=c["fg"],
                                       selectbackground=c["accent"], selectforeground=c["bg"],
                                       relief="flat", font=("Arial", 13), activestyle="none")
        self.history_list.pack(fill="both", expand=True, padx=12, pady=12)
        self.history_list.bind("<Double-Button-1>", self.recall_history)
        tk.Button(self.history_page, text="CLEAR HISTORY", command=self.clear_history,
                  bg=c["danger"], fg="white", relief="flat", padx=14, pady=9).pack(fill="x", pady=(10, 0))

        tk.Label(self.root, text="VOLTEX © ULTIMATE EDITION  |  DEG/RAD  |  SAFE AST ENGINE", bg=c["bg"], fg=c["muted"], font=("Arial", 10)).pack(pady=(0, 8))
        self.display.focus_set()

    def _build_buttons(self):
        c = self.colors
        self.scientific_frame = tk.Frame(self.button_area, bg=c["bg"])
        scientific = [
            ("sin", "sin("), ("cos", "cos("), ("tan", "tan("), ("√", "sqrt("),
            ("asin", "asin("), ("acos", "acos("), ("atan", "atan("), ("π", "pi"),
            ("sinh", "sinh("), ("cosh", "cosh("), ("tanh", "tanh("), ("e", "e"),
            ("log", "log("), ("ln", "ln("), ("nCr", "ncr("), ("nPr", "npr("),
        ]
        for i, (label, value) in enumerate(scientific):
            self._button(label, lambda v=value: self.insert(v), i // 4, i % 4, c["button"], c["accent"], parent=self.scientific_frame)
        for col in range(4): self.scientific_frame.columnconfigure(col, weight=1)
        for row in range(4): self.scientific_frame.rowconfigure(row, weight=1)

        self.standard_frame = tk.Frame(self.button_area, bg=c["bg"])
        self.standard_frame.pack(fill="both", expand=True)
        standard = [["MC", "MR", "M+", "M−", "C"], ["7", "8", "9", "⌫", "/"], ["4", "5", "6", "*", "%"], ["1", "2", "3", "-", "**"], ["0", ".", "(", ")", "+"], ["DEG", "RAD", "x²", "n!", "="]]
        for r, row in enumerate(standard):
            for col, value in enumerate(row):
                color = c["button"]
                if value == "=": color = "#087F75"
                if value == "C": color = c["danger"]
                self._button(value, lambda v=value: self.button_action(v), r, col, color, c["fg"], parent=self.standard_frame)
        for col in range(5): self.standard_frame.columnconfigure(col, weight=1)
        for row in range(len(standard)): self.standard_frame.rowconfigure(row, weight=1)

    def toggle_scientific(self):
        if self.scientific_visible:
            self.scientific_frame.pack_forget()
            self.scientific_visible = False
            self.status.set("VOLTEX | SCIENTIFIC KEYS HIDDEN")
        else:
            self.scientific_frame.pack(fill="x", before=self.standard_frame, pady=(0, 5))
            self.scientific_visible = True
            self.status.set("VOLTEX | SCIENTIFIC KEYS SHOWN")

    def show_history_page(self):
        self._refresh_history()
        self.calculator_page.pack_forget()
        self.history_page.pack(fill="both", expand=True)
        self.status.set("VOLTEX | FULL HISTORY")

    def show_calculator_page(self):
        self.history_page.pack_forget()
        self.calculator_page.pack(fill="both", expand=True)
        self.status.set("VOLTEX | SYSTEM READY")
        self.display.focus_set()

    def _button(self, label, command, row, col, bg, fg, parent=None):
        parent = parent or self.button_area
        tk.Button(parent, text=label, command=command, font=("Arial", 12, "bold"), bg=bg, fg=fg, activebackground=self.colors["accent"], activeforeground=self.colors["bg"], relief="flat").grid(row=row, column=col, sticky="nsew", padx=3, pady=3, ipady=9)

    def insert(self, value):
        self.display.insert(tk.INSERT, value); self.display.focus_set()

    def format_number(self, value):
        if isinstance(value, float):
            return f"{value:.{self.precision.get()}g}"
        return str(value)

    def update_live_preview(self, *_):
        source = self.expression.get().strip()
        if not source:
            self.live_preview.set("LIVE PREVIEW  |  Enter an expression")
            return
        try:
            result = self.evaluator.evaluate(source)
            self.live_preview.set(f"LIVE PREVIEW  |  {self.format_number(result)}")
        except (ValueError, TypeError, ZeroDivisionError, OverflowError):
            # Incomplete expressions are normal while the user is typing.
            self.live_preview.set("LIVE PREVIEW  |  …")

    def clear(self): self.expression.set(""); self.status.set("VOLTEX | CLEARED")
    def backspace(self):
        pos = self.display.index(tk.INSERT)
        if pos > 0:
            self.display.delete(pos - 1, pos)

    def button_action(self, value):
        if value == "C": self.clear()
        elif value == "⌫": self.backspace()
        elif value == "=": self.solve()
        elif value == "DEG" or value == "RAD":
            self.angle_mode = value; self.evaluator.angle_mode = value; self.status.set("ANGLE MODE: " + value)
        elif value == "x²": self.insert("**2")
        elif value == "n!": self.insert("factorial(")
        elif value == "M+": self.memory += self._current_value(); self._update_memory()
        elif value == "M−": self.memory -= self._current_value(); self._update_memory()
        elif value == "MR": self.insert(str(self.memory))
        elif value == "MC": self.memory = 0.0; self._update_memory()
        else: self.insert(value)

    def _current_value(self):
        try: return float(self.evaluator.evaluate(self.expression.get()))
        except Exception: return 0.0

    def _update_memory(self): self.memory_label.set(f"M: {self.memory:g}"); self.status.set("MEMORY UPDATED")

    def solve(self):
        source = self.expression.get().strip()
        if not source: return
        try:
            result = self.evaluator.evaluate(source)
            result_text = self.format_number(result)
            self.history.append({"expression": source, "result": result_text, "time": datetime.now().isoformat(timespec="seconds")})
            self.history = self.history[-500:]; self.save_history(); self._refresh_history()
            self.expression.set(result_text); self.status.set("VOLTEX | CALCULATION SUCCESS")
        except ZeroDivisionError: self.status.set("ERROR | DIVISION BY ZERO")
        except (ValueError, TypeError, OverflowError) as exc: self.status.set("ERROR | " + str(exc))
        except Exception: self.status.set("ERROR | INVALID CALCULATION")

    def copy_result(self):
        if self.expression.get():
            self.root.clipboard_clear(); self.root.clipboard_append(self.expression.get()); self.status.set("RESULT COPIED")

    def _refresh_history(self):
        self.history_list.delete(0, tk.END)
        query = self.history_search.get().strip().lower()
        self.visible_history = [item for item in self.history[-500:] if not query or query in str(item.get("expression", "")).lower() or query in str(item.get("result", "")).lower()]
        for item in self.visible_history:
            self.history_list.insert(tk.END, f"{item.get('expression', '')} = {item.get('result', '')}")

    def export_history(self):
        if not self.history:
            self.status.set("HISTORY | NOTHING TO EXPORT")
            return
        path = filedialog.asksaveasfilename(parent=self.root, title="Export VOLTEX history", defaultextension=".csv", filetypes=[("CSV files", "*.csv")], initialfile="voltex_history.csv")
        if not path:
            return
        try:
            with open(path, "w", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(file, fieldnames=["time", "expression", "result"])
                writer.writeheader()
                writer.writerows({key: item.get(key, "") for key in writer.fieldnames} for item in self.history[-500:])
            self.status.set("HISTORY | CSV EXPORTED")
        except OSError as exc:
            messagebox.showerror("Export error", str(exc), parent=self.root)

    def recall_history(self, _event=None):
        selection = self.history_list.curselection()
        if selection:
            item = self.visible_history[selection[0]]; self.expression.set(item.get("result", "")); self.status.set("HISTORY | RESULT LOADED")

    def clear_history(self):
        self.history.clear(); self.save_history(); self._refresh_history(); self.status.set("HISTORY CLEARED")

    def change_theme(self):
        # Rebuild the interface so every widget receives the selected palette.
        self.theme_name = self.theme_var.get(); self.colors = THEMES[self.theme_name]
        for widget in self.root.winfo_children(): widget.destroy()
        self._build_ui(); self._refresh_history()

    def open_converter(self):
        win = tk.Toplevel(self.root); win.title("VOLTEX | Unit Converter"); win.configure(bg=self.colors["bg"]); win.resizable(False, False)
        c = self.colors; category = tk.StringVar(value="Length"); amount = tk.StringVar(value="1"); source = tk.StringVar(value="Meters"); target = tk.StringVar(value="Kilometers"); result = tk.StringVar(value="Result: —")
        units = {
            "Length": {"Meters": 1, "Kilometers": 1000, "Centimeters": .01, "Millimeters": .001, "Miles": 1609.344, "Feet": .3048, "Inches": .0254},
            "Weight": {"Kilograms": 1, "Grams": .001, "Milligrams": .000001, "Pounds": .45359237, "Ounces": .028349523125},
            "Distance": {"Meters": 1, "Kilometers": 1000, "Miles": 1609.344, "Feet": .3048},
            "Speed": {"Meters/sec": 1, "Kilometers/hour": 1/3.6, "Miles/hour": .44704, "Feet/sec": .3048},
        }
        def update_units(*_):
            opts = list(units[category.get()]); a.set(opts[0]); b.set(opts[1] if len(opts) > 1 else opts[0]); menu_a.configure(values=opts); menu_b.configure(values=opts)
        def convert():
            try:
                value = float(amount.get()); cat = category.get()
                if cat == "Temperature":
                    x = value
                    if a.get() == "Celsius": base = x
                    elif a.get() == "Fahrenheit": base = (x - 32) * 5/9
                    else: base = x - 273.15
                    out = base if b.get() == "Celsius" else base * 9/5 + 32 if b.get() == "Fahrenheit" else base + 273.15
                else: out = value * units[cat][a.get()] / units[cat][b.get()]
                result.set(f"Result: {out:.10g}")
            except (ValueError, KeyError): result.set("Result: Check input and units")
        a, b = tk.StringVar(value="Meters"), tk.StringVar(value="Kilometers")
        tk.Label(win, text="UNIT CONVERTER", bg=c["bg"], fg=c["accent"], font=("Arial", 18, "bold")).pack(padx=18, pady=12)
        tk.Label(win, text="Category", bg=c["bg"], fg=c["fg"]).pack()
        cat_menu = ttk.Combobox(win, textvariable=category, values=["Length", "Weight", "Temperature", "Distance", "Speed"], state="readonly"); cat_menu.pack(fill="x", padx=18, pady=4)
        def category_changed(*_):
            if category.get() == "Temperature":
                opts = ["Celsius", "Fahrenheit", "Kelvin"]; a.set(opts[0]); b.set(opts[1]); menu_a.configure(values=opts); menu_b.configure(values=opts)
            else: update_units()
        cat_menu.bind("<<ComboboxSelected>>", category_changed)
        tk.Entry(win, textvariable=amount, font=("Arial", 17)).pack(fill="x", padx=18, pady=8)
        menu_a = ttk.Combobox(win, textvariable=a, state="readonly", values=list(units["Length"])); menu_a.pack(fill="x", padx=18, pady=4)
        menu_b = ttk.Combobox(win, textvariable=b, state="readonly", values=list(units["Length"])); menu_b.pack(fill="x", padx=18, pady=4)
        tk.Button(win, text="CONVERT", command=convert, bg=c["button"], fg=c["accent"], relief="flat").pack(fill="x", padx=18, pady=10)
        tk.Label(win, textvariable=result, bg=c["bg"], fg=c["fg"], font=("Arial", 14, "bold")).pack(pady=8)

    def open_graph(self):
        win = tk.Toplevel(self.root); win.title("VOLTEX | Function Graph"); win.geometry("700x500"); win.configure(bg=self.colors["bg"])
        c = self.colors; expr = tk.StringVar(value="sin(x)"); xmin = tk.StringVar(value="-10"); xmax = tk.StringVar(value="10")
        controls = tk.Frame(win, bg=c["bg"]); controls.pack(fill="x", padx=10, pady=10)
        for label, var, width in [("f(x) =", expr, 22), ("X min", xmin, 7), ("X max", xmax, 7)]:
            tk.Label(controls, text=label, bg=c["bg"], fg=c["fg"]).pack(side="left"); tk.Entry(controls, textvariable=var, width=width).pack(side="left", padx=4)
        canvas = tk.Canvas(win, bg=c["panel"], highlightthickness=0); canvas.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        redraw_job = {"id": None}

        def plot(show_errors=False):
            canvas.delete("all")
            try:
                lo, hi = float(xmin.get()), float(xmax.get())
                if not lo < hi or hi - lo > 10000: raise ValueError
                expression = expr.get().replace("^", "**")
                # Graph evaluator permits x as a variable; the calculator evaluator remains constant-only.
                def f(x): return GraphEvaluator(self.angle_mode).evaluate(expression, x)
                w, h = max(canvas.winfo_width(), 300), max(canvas.winfo_height(), 200); midx, midy = w/2, h/2
                scale_x, scale_y = w/(hi-lo), h/4
                canvas.create_line(0, midy, w, midy, fill=c["muted"]); canvas.create_line(midx, 0, midx, h, fill=c["muted"])
                points = []; n = 700
                for i in range(n+1):
                    x = lo + (hi-lo)*i/n
                    try:
                        y = f(x)
                        if not math.isfinite(y) or abs(y) > 1e6: points.append(None); continue
                        px = (x-lo)*scale_x; py = midy-y*scale_y
                        points.append((px, py))
                    except Exception: points.append(None)
                previous = None
                for point in points:
                    if point is None: previous = None; continue
                    if previous is not None and abs(point[1]-previous[1]) < h*2:
                        canvas.create_line(previous[0], previous[1], point[0], point[1], fill=c["accent"], width=2)
                    previous = point
                canvas.create_text(10, 10, anchor="nw", fill=c["fg"], text=f"y = {expression}    x ∈ [{lo:g}, {hi:g}]")
            except Exception:
                if show_errors:
                    messagebox.showerror("Graph error", "Invalid function or X range. Use x and supported functions.", parent=win)

        def schedule_live_plot(*_):
            if redraw_job["id"] is not None:
                try:
                    win.after_cancel(redraw_job["id"])
                except tk.TclError:
                    pass
            redraw_job["id"] = win.after(250, lambda: plot(False))

        for variable in (expr, xmin, xmax):
            variable.trace_add("write", schedule_live_plot)

        tk.Button(controls, text="PLOT", command=lambda: plot(True), bg=c["button"], fg=c["accent"], relief="flat").pack(side="left", padx=8)
        win.after(150, lambda: plot(False))


class GraphEvaluator:
    """Restricted scalar evaluator for graph expressions, with x as the only variable."""
    def __init__(self, angle_mode): self.safe = SafeEvaluator(angle_mode)
    def evaluate(self, expression, x):
        expression = expression.strip()
        if not expression or len(expression) > MAX_EXPR_LENGTH:
            raise ValueError("Graph expression must be 1-300 characters")
        try:
            tree = ast.parse(expression, mode="eval")
        except (SyntaxError, ValueError) as exc:
            raise ValueError("Invalid graph expression syntax") from exc
        if len(list(ast.walk(tree))) > MAX_AST_NODES:
            raise ValueError("Graph expression too complex")
        x = checked(x)

        def walk(node):
            if isinstance(node, ast.Expression):
                return walk(node.body)
            if isinstance(node, ast.Name) and node.id == "x":
                return x
            if isinstance(node, ast.Constant) and type(node.value) in (int, float):
                return checked(node.value)
            if isinstance(node, ast.Name):
                return self.safe._node(node)
            if isinstance(node, ast.BinOp) and type(node.op) in BIN_OPS:
                a, b = walk(node.left), walk(node.right)
                if isinstance(node.op, ast.Pow) and (abs(b) > 20 or abs(a) > 1e6):
                    raise ValueError("Graph power limit")
                return checked(BIN_OPS[type(node.op)](a, b))
            if isinstance(node, ast.UnaryOp) and type(node.op) in UNARY_OPS:
                return checked(UNARY_OPS[type(node.op)](walk(node.operand)))
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                if node.keywords or len(node.args) not in (1, 2):
                    raise ValueError("Invalid graph function arguments")
                args = [walk(arg) for arg in node.args]
                name = node.func.id
                if name == "log" and len(args) == 2:
                    return checked(math.log(args[0], args[1]))
                if len(args) != 1:
                    raise ValueError("Function arity")
                proxy = ast.Expression(body=ast.Call(
                    func=ast.Name(id=name, ctx=ast.Load()),
                    args=[ast.Constant(value=args[0])],
                    keywords=[]
                ))
                return self.safe._node(proxy)
            raise ValueError("Unsupported graph expression element")

        return checked(walk(tree))


def main():
    root = tk.Tk()
    VoltexApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
