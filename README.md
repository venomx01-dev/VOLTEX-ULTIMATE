# VOLTEX ULTIMATE

A Python-based scientific calculator with a Tkinter graphical interface.

## Current version

**V2.3**

## Features

- Basic arithmetic and scientific calculations
- Safe mathematical expression evaluation
- Degree (DEG) and Radian (RAD) modes
- Scientific functions
- Memory functions
- Calculation history saved locally
- Live calculation preview
- Graph plotting with live preview
- Unit converter
- History search
- Export calculation history to CSV
- Adjustable decimal precision
- Keyboard shortcuts
- Multiple themes

## Requirements

- Python 3
- Tkinter (usually included with Python; on some Linux distributions install the Tk package separately)
- Matplotlib for graph plotting, if it is not already installed

## Run on Linux

Clone the repository:

```bash
git clone https://github.com/venomx01-dev/VOLTEX-ULTIMATE.git
cd VOLTEX-ULTIMATE
```

Run V2.3:

```bash
python3 voltex_calculator_v2.3.py
```

If Tkinter is missing on Kali/Debian-based systems:

```bash
sudo apt update
sudo apt install python3-tk
```

For graph plotting, install Matplotlib if needed:

```bash
python3 -m pip install matplotlib
```

## Keyboard shortcuts

| Shortcut | Action |
|---|---|
| Enter | Calculate |
| Esc | Clear / close current input state |
| Ctrl + L | Clear input |
| Ctrl + C | Copy result (when supported by the app) |
| Ctrl + H | Open history |
| Ctrl + E | Export history |

## Project structure

```text
VOLTEX-ULTIMATE/
├── README.md
├── voltex_calculator.py
├── voltex_calculator_v2.py
├── voltex_calculator_v2.1.py
├── voltex_calculator_v2.2.py
└── voltex_calculator_v2.3.py
```

Earlier versions are kept in the repository so the project history remains available. V2.3 is the current version.

## Roadmap

Planned improvements may include UI refinements, additional scientific functions, stronger validation, and expanded documentation.

## Author

GitHub: [@venomx01-dev](https://github.com/venomx01-dev)

## License

No license has been specified yet. Please contact the repository owner before reusing or redistributing this project.
