"""
board.py – The grid container widget for Flow Free.

Lays out an N×N grid of FlowCell widgets and exposes a `refresh_cells`
method so the App can push visual updates after game-state changes.
"""

from __future__ import annotations

from textual.app import ComposeResult
from textual.widget import Widget

from flow_free.core.game_state import GameState
from flow_free.ui.cell import FlowCell


class FlowBoard(Widget):
    """Container that holds the N×N grid of FlowCell widgets."""

    DEFAULT_CSS = ""

    def __init__(self, state: GameState, **kwargs: object) -> None:
        super().__init__(**kwargs)  # type: ignore[arg-type]
        self._state = state
        self._cells: dict[tuple[int, int], FlowCell] = {}

    # ------------------------------------------------------------------
    # Composition
    # ------------------------------------------------------------------

    def compose(self) -> ComposeResult:
        size = self._state.size
        for row in range(size):
            for col in range(size):
                cell = FlowCell(row, col, id=f"cell-{row}-{col}")
                self._cells[(row, col)] = cell
                yield cell

    def on_mount(self) -> None:
        # Apply grid layout via inline styles based on grid size
        size = self._state.size
        self.styles.grid_size_columns = size  # type: ignore[assignment]
        self.styles.grid_size_rows = size      # type: ignore[assignment]
        # Resize board widget to match grid dimensions (7×3 per cell + 2 border)
        self.styles.width = size * 7 + 2
        self.styles.height = size * 3 + 2
        self.refresh_all_cells()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def refresh_all_cells(self) -> None:
        """Repaint every cell from the current game state."""
        for (row, col), cell in self._cells.items():
            self._update_cell(row, col, cell)

    def refresh_cells_for_colors(self, colors: list[str]) -> None:
        """Repaint only the cells belonging to the given list of colors.

        Also repaints any cell that used to belong to those colors (so that
        severed/cleared segments are erased).  We do a full scan to keep
        things simple – the grid is at most 9×9 so this is cheap.
        """
        self.refresh_all_cells()

    def _update_cell(self, row: int, col: int, cell: FlowCell) -> None:
        state = self._state
        color, glyph = state.glyph_for_cell(row, col)

        # Is this position an endpoint?
        ep_color = state.is_endpoint(row, col)
        is_ep = ep_color is not None

        # Endpoints always show their color even when no path has been drawn
        if color is None and is_ep:
            color = ep_color
            glyph = "◉"

        is_cur = (row == state.cursor_row and col == state.cursor_col)
        cell.update_display(glyph, color, is_ep, is_cur)
