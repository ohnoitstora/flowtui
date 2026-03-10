# flowtui

A terminal-based **Flow Free** clone built with [Textual](https://github.com/Textualize/textual).

Draw colored paths to connect matching endpoints and fill every cell on the board.

![flowtui screenshot](https://raw.githubusercontent.com/ohnoitstora/flowtui/main/screenshot.png)

---

## Features

- 5×5 puzzle with a mathematically verified 100 % board-fill solution
- Mouse drag **and** keyboard (arrow keys + Enter) controls
- Path cutting — crossing another color's pipe breaks it automatically
- Win overlay with any-key-to-restart

---

## Requirements

- Python 3.11+
- [Textual](https://github.com/Textualize/textual) ≥ 8.0.0

---

## Install & Run

```bash
git clone https://github.com/ohnoitstora/flowtui.git
cd flowtui
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

---

## Controls

| Key / Action | Effect |
|---|---|
| `↑ ↓ ← →` | Move cursor |
| `Enter` / `Space` | Start / stop drawing |
| `Esc` | Cancel current path |
| `R` | Reset board |
| `Q` | Quit |
| **Click** an endpoint | Start drawing with mouse |
| **Drag** to a cell | Extend path |
| **Release** | Stop drawing |

---

## Project Structure

```
flow_free/
├── core/
│   ├── game_state.py     # Pure game logic (paths, cursor, win detection)
│   └── level_data.py     # Hardcoded level endpoints
├── ui/
│   ├── board.py          # 5×5 grid widget
│   └── cell.py           # Individual cell widget + mouse messages
├── styles/
│   └── main.tcss         # Textual CSS (Swiss-style dark theme)
└── app.py                # Root Textual app
main.py                   # Entry point
```

---

## License

MIT
