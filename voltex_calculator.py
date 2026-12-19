import tkinter as tk
import ast
import operator
import math

# =====================================
# VOLTEX CALCULATOR - ULTIMATE EDITION
# =====================================

BG = "#0B1118"
PANEL = "#151F2B"
BTN = "#233343"
CYAN = "#00E5CC"
WHITE = "#FFFFFF"
RED = "#E74C5B"

history_data = []
angle_mode = "DEG"

OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


def check_result(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("Invalid result")

    if isinstance(value, int) and value.bit_length() > 340:
        raise ValueError("Result too large")

    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError("Invalid result")

    if abs(value) > 10**100:
        raise ValueError("Result too large")

    return value


def calculate(node):
    if isinstance(node, ast.Expression):
        return calculate(node.body)

    if isinstance(node, ast.Constant):
        if type(node.value) not in (int, float):
            raise ValueError("Invalid number")
        return check_result(node.value)

    if isinstance(node, ast.Name):
        constants = {"pi": math.pi, "e": math.e}
        if node.id not in constants:
            raise ValueError("Unknown constant")
        return constants[node.id]

    if isinstance(node, ast.BinOp):
        op = type(node.op)
        if op not in OPS:
            raise ValueError("Invalid operator")

        a = calculate(node.left)
        b = calculate(node.right)

        if op == ast.Pow:
            if abs(b) > 100:
                raise ValueError("Power limit exceeded")
            if abs(a) > 10**10 and abs(b) > 1:
                raise ValueError("Power limit exceeded")

        return check_result(OPS[op](a, b))

    if isinstance(node, ast.UnaryOp):
        op = type(node.op)
        if op not in OPS:
            raise ValueError("Invalid operator")
        return check_result(OPS[op](calculate(node.operand)))

    if isinstance(node, ast.Call):
        if not isinstance(node.func, ast.Name):
            raise ValueError("Invalid function")
        if node.keywords:
            raise ValueError("Invalid arguments")

        name = node.func.id
        args = [calculate(arg) for arg in node.args]

        def trig(function, x):
            if angle_mode == "DEG":
                x = math.radians(x)
            return function(x)

        functions = {
            "sqrt": (math.sqrt, 1),
            "sin": (lambda x: trig(math.sin, x), 1),
            "cos": (lambda x: trig(math.cos, x), 1),
            "tan": (lambda x: trig(math.tan, x), 1),
            "log": (math.log10, 1),
            "ln": (math.log, 1),
            "abs": (abs, 1),
            "floor": (math.floor, 1),
            "ceil": (math.ceil, 1),
            "factorial": (math.factorial, 1),
            "exp": (math.exp, 1),
        }

        if name == "log" and len(args) == 2:
            return check_result(math.log(args[0], args[1]))

        if name not in functions:
            raise ValueError("Unknown function")

        func, count = functions[name]
        if len(args) != count:
            raise ValueError("Wrong number of arguments")

        if name == "factorial":
            if (
                args[0] < 0
                or args[0] > 170
                or not float(args[0]).is_integer()
            ):
                raise ValueError("Factorial needs an integer from 0 to 170")
            # math.factorial requires an int, not a float such as 5.0
            args[0] = int(args[0])

        return check_result(func(*args))

    raise ValueError("Invalid expression")


def safe_calculate(expression):
    if len(expression) > 300:
        raise ValueError("Expression too long")

    tree = ast.parse(expression, mode="eval")
    nodes = list(ast.walk(tree))

    if len(nodes) > 100:
        raise ValueError("Expression too complex")

    if any(isinstance(n, ast.Call) and len(n.args) > 2 for n in nodes):
        raise ValueError("Too many arguments")

    return calculate(tree)


# =====================================
# MAIN WINDOW
# =====================================

root = tk.Tk()
root.title("VOLTEX ULTIMATE")
root.geometry("460x720")
root.minsize(400, 650)
root.configure(bg=BG)

expression = tk.StringVar()
status = tk.StringVar(value="VOLTEX | SYSTEM READY")


# =====================================
# HEADER
# =====================================

tk.Label(
    root,
    text="VOLTEX",
    font=("Arial", 27, "bold"),
    bg=BG,
    fg=CYAN,
).pack(pady=(12, 0))

tk.Label(
    root,
    text="ULTIMATE SCIENTIFIC CALCULATOR",
    font=("Arial", 9, "bold"),
    bg=BG,
    fg=WHITE,
).pack(pady=3)


# =====================================
# DISPLAY
# =====================================

display = tk.Entry(
    root,
    textvariable=expression,
    font=("Arial", 23),
    bg=PANEL,
    fg=WHITE,
    insertbackground=CYAN,
    relief="flat",
    justify="right",
    bd=12,
)
display.pack(fill="x", padx=15, pady=12, ipady=10)

tk.Label(
    root,
    textvariable=status,
    font=("Arial", 9),
    bg=BG,
    fg=CYAN,
).pack(pady=3)


# =====================================
# FUNCTIONS
# =====================================

def press(value):
    expression.set(expression.get() + value)
    status.set("VOLTEX | READY")


def clear():
    expression.set("")
    status.set("VOLTEX | CLEARED")


def backspace():
    expression.set(expression.get()[:-1])


def toggle_angle():
    global angle_mode
    angle_mode = "RAD" if angle_mode == "DEG" else "DEG"
    angle_button.config(text=angle_mode)
    status.set("Angle mode: " + angle_mode)


def solve():
    original = expression.get().strip()
    if not original:
        return

    try:
        result = safe_calculate(original)

        if isinstance(result, float) and result.is_integer():
            result = int(result)

        result_text = str(result)
        history_data.append((original, result_text))
        history_list.insert(tk.END, f"{original} = {result_text}")
        history_list.yview(tk.END)

        status.set("VOLTEX | CALCULATION SUCCESS")
        expression.set(result_text)

    except ZeroDivisionError:
        status.set("ERROR | DIVISION BY ZERO")
    except (SyntaxError, ValueError, TypeError, OverflowError) as error:
        status.set("ERROR | " + str(error))
    except Exception:
        status.set("ERROR | INVALID CALCULATION")


def copy_result():
    if expression.get():
        root.clipboard_clear()
        root.clipboard_append(expression.get())
        status.set("RESULT COPIED")


def recall_history(event=None):
    selection = history_list.curselection()
    if selection:
        index = selection[0]
        expression.set(history_data[index][1])
        status.set("HISTORY | RESULT LOADED")


def clear_history():
    history_data.clear()
    history_list.delete(0, tk.END)
    status.set("HISTORY CLEARED")


def key_press(event):
    if event.keysym == "Return":
        solve()
        return "break"
    if event.keysym == "Escape":
        clear()
        return "break"


root.bind("<Return>", key_press)
root.bind("<Escape>", key_press)


# =====================================
# SCIENTIFIC BUTTONS
# =====================================

sci_frame = tk.Frame(root, bg=BG)
sci_frame.pack(fill="x", padx=12, pady=5)

scientific = [
    ("sin", "sin("),
    ("cos", "cos("),
    ("tan", "tan("),
    ("√", "sqrt("),
    ("log", "log("),
    ("ln", "ln("),
    ("π", "pi"),
    ("e", "e"),
    ("x²", "**2"),
    ("xʸ", "**"),
    ("n!", "factorial("),
    ("abs", "abs("),
]

for i, (label, value) in enumerate(scientific):
    tk.Button(
        sci_frame,
        text=label,
        font=("Arial", 11, "bold"),
        bg=BTN,
        fg=CYAN,
        activebackground=CYAN,
        activeforeground=BG,
        relief="flat",
        command=lambda v=value: press(v),
    ).grid(
        row=i // 4,
        column=i % 4,
        sticky="nsew",
        padx=3,
        pady=3,
        ipady=7,
    )

for i in range(4):
    sci_frame.columnconfigure(i, weight=1)


# =====================================
# STANDARD BUTTONS
# =====================================

button_frame = tk.Frame(root, bg=BG)
button_frame.pack(expand=True, fill="both", padx=12, pady=8)

buttons = [
    ["C", "⌫", "(", ")", "/"],
    ["7", "8", "9", "%", "*"],
    ["4", "5", "6", "-", "**"],
    ["1", "2", "3", "+", "pi"],
    ["0", ".", "ANGLE", "=", "COPY"],
]


def button_click(value):
    if value == "C":
        clear()
    elif value == "⌫":
        backspace()
    elif value == "=":
        solve()
    elif value == "COPY":
        copy_result()
    elif value == "ANGLE":
        toggle_angle()
    else:
        press(value)


for r, row in enumerate(buttons):
    for c, value in enumerate(row):
        color = BTN
        foreground = WHITE

        if value == "=":
            color = "#008F83"
        elif value == "C":
            color = RED
        elif value == "COPY":
            color = "#38536C"
        elif value == "ANGLE":
            color = "#006B85"

        tk.Button(
            button_frame,
            text=angle_mode if value == "ANGLE" else value,
            font=("Arial", 12, "bold"),
            bg=color,
            fg=foreground,
            activebackground=CYAN,
            activeforeground=BG,
            relief="flat",
            command=lambda v=value: button_click(v),
        ).grid(
            row=r,
            column=c,
            sticky="nsew",
            padx=3,
            pady=3,
        )

for i in range(5):
    button_frame.rowconfigure(i, weight=1)
    button_frame.columnconfigure(i, weight=1)

# Keep a reference to the angle toggle button so its label can update.
angle_button = button_frame.grid_slaves(row=4, column=2)[0]


# =====================================
# HISTORY PANEL
# =====================================

history_frame = tk.Frame(root, bg=PANEL)
history_frame.pack(fill="x", padx=12, pady=(2, 12))

history_header = tk.Frame(history_frame, bg=PANEL)
history_header.pack(fill="x", padx=8, pady=5)

tk.Label(
    history_header,
    text="CALCULATION HISTORY",
    font=("Arial", 10, "bold"),
    bg=PANEL,
    fg=CYAN,
).pack(side="left")

tk.Button(
    history_header,
    text="CLEAR HISTORY",
    font=("Arial", 8, "bold"),
    bg=RED,
    fg=WHITE,
    relief="flat",
    command=clear_history,
).pack(side="right")

history_list = tk.Listbox(
    history_frame,
    height=4,
    bg=BG,
    fg=WHITE,
    selectbackground=CYAN,
    selectforeground=BG,
    font=("Arial", 10),
    relief="flat",
)
history_list.pack(fill="x", padx=8, pady=(0, 8))
history_list.bind("<Double-Button-1>", recall_history)


# =====================================
# FOOTER
# =====================================

tk.Label(
    root,
    text="VOLTEX © ULTIMATE EDITION",
    font=("Arial", 8, "bold"),
    bg=BG,
    fg=CYAN,
).pack(pady=(0, 8))

display.focus_set()
root.mainloop()
