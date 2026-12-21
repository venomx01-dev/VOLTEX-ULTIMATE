# VOLTEX ULTIMATE

<p align="center">
  <strong>Python Scientific Calculator</strong><br>
  A Tkinter-based calculator with scientific functions, live preview, graphing, and calculation history.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Version-2.3-00bfa6" alt="Version 2.3">
  <img src="https://img.shields.io/badge/Python-3.9%2B-blue" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/License-MIT-green" alt="MIT License">
</p>

## Latest release

**V2.3** is the latest version.

## Features

- Basic arithmetic and scientific calculations
- Safe mathematical expression evaluator
- DEG and RAD angle modes
- Scientific functions, constants, factorial, combinations, and permutations
- Memory functions
- Live calculation preview
- Function graph plotter with live preview
- Unit converter
- Calculation history saved locally
- History search
- Export history to CSV
- Adjustable decimal precision
- Multiple interface themes
- Keyboard shortcuts

## 📸 VOLTEX Calculator Preview

![VOLTEX V2.3 Screenshot](voltex-v2.3.png)


## Original calculator file

The repository also includes `voltex_calculator.py`, the original VOLTEX calculator program. It is a standalone Tkinter scientific calculator featuring:

- Basic arithmetic and scientific operations
- DEG / RAD angle switching
- Safe expression evaluation using Python's AST
- Constants such as `pi` and `e`
- Calculation history during the current session
- Copy result and keyboard shortcuts

To run this original file instead of the latest V2.3 release:

```bash
python3 voltex_calculator.py
```

The original file and the versioned V2.x files are kept separately. Running one file does not replace or modify another.

## Requirements

- Python 3.9 or newer
- Tkinter (usually included with desktop Python; on Kali/Debian, install it with `sudo apt install python3-tk`)

## Run on Kali Linux / Debian / Ubuntu

Clone the repository:

```bash
git clone https://github.com/venomx01-dev/VOLTEX-ULTIMATE.git
cd VOLTEX-ULTIMATE
```

Run the latest version:

```bash
python3 voltex_calculator_v2.3.py
```

If Tkinter is missing:

```bash
sudo apt update
sudo apt install python3-tk
```

## Keyboard shortcuts

| Shortcut | Action |
|---|---|
| Enter | Calculate |
| Esc | Clear input |
| Ctrl + L | Clear input |
| Ctrl + C | Copy current display |
| Ctrl + H | Open calculation history |
| Ctrl + E | Export history to CSV |

## Project files

```text
VOLTEX-ULTIMATE/
├── README.md
├── LICENSE
├── voltex-v2.3.png
├── voltex_calculator.py
├── voltex_calculator_v2.0.py
├── voltex_calculator_v2.1.py
├── voltex_calculator_v2.2.py
└── voltex_calculator_v2.3.py
```

Each version is kept as a separate Python file. **V2.3 is the current version.**

## License

This project is licensed under the **MIT License**. See the [LICENSE](LICENSE) file for details.

## Author

GitHub: [@venomx01-dev](https://github.com/venomx01-dev)
