"""
app.py – Main Textual application for Flow Free.

Responsibilities:
- Own the GameState instance.
- Handle keyboard navigation (arrows + Enter/Space to draw).
- Handle mouse drag events from FlowCell widgets.
- Drive Board refresh after state mutations.
- Show win screen.
"""

from __future__ import annotations

from textual.app import App, ComposeResult
from textual.widgets import Static, Label
from textual.widget import Widget

from flow_free.core.game_state import GameState
from flow_free.core.level_data import LEVELS, DEFAULT_LEVEL
from flow_free.ui.board import FlowBoard
from flow_free.ui.cell import FlowCell


# ---------------------------------------------------------------------------
# Helper widgets
# ---------------------------------------------------------------------------

class Header(Static):
    """Top bar showing the title and current drawing mode."""

    DEFAULT_CSS = "Header { width: 100%; }"

    def __init__(self, **kwargs: object) -> None:
        super().__init__("", **kwargs)  # type: ignore[arg-type]
        self._drawing = False
        self._color: str | None = None

    def set_state(self, drawing: bool, color: str | None) -> None:
        if drawing == self._drawing and color == self._color:
            return
        self._drawing = drawing
        self._color = color
        self.refresh()

    def render(self) -> str:  # type: ignore[override]
        if self._drawing and self._color:
            return f"  FLOW FREE  ─  drawing [{self._color.upper()}]"
        return "  FLOW FREE"


class Footer(Static):
    """Bottom bar with key hints."""

    DEFAULT_CSS = "Footer { width: 100%; }"

    def render(self) -> str:  # type: ignore[override]
        return (
            "  [↑↓←→] Move   "
            "[Enter] Select/Draw   "
            "[Esc] Cancel   "
            "[R] Reset   "
            "[Q] Quit"
        )


class WinOverlay(Widget):
    """Full-screen congratulatory overlay shown on win."""

    def compose(self) -> ComposeResult:
        yield Label("◉  SOLVED  ◉", id="win-label")
        yield Label("Press any key to play again", id="win-hint")


# ---------------------------------------------------------------------------
# Main app
# ---------------------------------------------------------------------------

class FlowFreeApp(App):
    """The root Textual application."""

    CSS_PATH = "styles/main.tcss"

    BINDINGS = [
        ("up",     "move_up",    "Up"),
        ("down",   "move_down",  "Down"),
        ("left",   "move_left",  "Left"),
        ("right",  "move_right", "Right"),
        ("enter",  "select",     "Select"),
        ("space",  "select",     "Select"),
        ("escape", "cancel",     "Cancel"),
        ("r",      "reset",      "Reset"),
        ("q",      "quit",       "Quit"),
    ]

    def __init__(self, level_key: str = DEFAULT_LEVEL, **kwargs: object) -> None:
        super().__init__(**kwargs)  # type: ignore[arg-type]
        level = LEVELS[level_key]
        self._state = GameState(
            size=level["size"],
            endpoints=level["endpoints"],
        )
        self._board: FlowBoard | None = None
        self._header: Header | None = None
        self._won: bool = False

    # ------------------------------------------------------------------
    # Composition
    # ------------------------------------------------------------------

    def compose(self) -> ComposeResult:
        header = Header(id="header")
        self._header = header
        yield header
        board = FlowBoard(self._state, id="board")
        self._board = board
        yield board
        yield Footer(id="footer")

    # ------------------------------------------------------------------
    # Keyboard actions
    # ------------------------------------------------------------------

    def action_move_up(self) -> None:
        self._keyboard_move(-1, 0)

    def action_move_down(self) -> None:
        self._keyboard_move(1, 0)

    def action_move_left(self) -> None:
        self._keyboard_move(0, -1)

    def action_move_right(self) -> None:
        self._keyboard_move(0, 1)

    def action_select(self) -> None:
        if self._won:
            return
        self._state.keyboard_select()
        if self._board:
            self._board.refresh_all_cells()
        self._sync_header()
        self._check_win()

    def action_cancel(self) -> None:
        """Stop drawing without completing the path."""
        if self._state.is_drawing:
            self._state.stop_draw()
            if self._board:
                self._board.refresh_all_cells()
            self._sync_header()

    def _keyboard_move(self, dr: int, dc: int) -> None:
        if self._won:
            return
        self._state.keyboard_move(dr, dc)
        if self._board:
            self._board.refresh_all_cells()
        self._sync_header()
        self._check_win()

    # ------------------------------------------------------------------
    # Mouse drag event handlers (messages from FlowCell)
    # ------------------------------------------------------------------

    def on_flow_cell_cell_mouse_down(self, msg: FlowCell.CellMouseDown) -> None:
        if self._won:
            return
        # Sync cursor position to mouse
        self._state.cursor_row = msg.row
        self._state.cursor_col = msg.col
        self._state.start_draw(msg.row, msg.col)
        if self._board:
            self._board.refresh_all_cells()
        self._sync_header()

    def on_flow_cell_cell_mouse_enter(self, msg: FlowCell.CellMouseEnter) -> None:
        if self._won or not self._state.is_drawing:
            return
        self._state.cursor_row = msg.row
        self._state.cursor_col = msg.col
        self._state.extend_draw(msg.row, msg.col)
        if self._board:
            self._board.refresh_all_cells()
        self._sync_header()
        self._check_win()

    def on_flow_cell_cell_mouse_up(self, _msg: FlowCell.CellMouseUp) -> None:
        if self._won:
            return
        self._state.stop_draw()
        self._sync_header()

    def on_mouse_up(self, _event: object) -> None:
        if self._state.is_drawing:
            self._state.stop_draw()
            self._sync_header()

    # ------------------------------------------------------------------
    # Win detection
    # ------------------------------------------------------------------

    def _check_win(self) -> None:
        if self._won:
            return
        if self._state.is_solved():
            self._won = True
            self.mount(WinOverlay(id="win-overlay"))

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _sync_header(self) -> None:
        if self._header:
            self._header.set_state(self._state.is_drawing, self._state.current_color)

    # ------------------------------------------------------------------
    # Key actions
    # ------------------------------------------------------------------

    def on_key(self, event: object) -> None:
        """Any key dismisses the win overlay and resets the board."""
        if self._won:
            self.action_reset()

    def action_reset(self) -> None:
        self._won = False
        try:
            self.query_one("#win-overlay").remove()
        except Exception:
            pass
        self._state.reset()
        if self._board:
            self._board.refresh_all_cells()
        self._sync_header()

    def action_quit(self) -> None:
        self.exit()
