"""
cell.py – Individual grid cell widget for Flow Free.

Each FlowCell corresponds to one (row, col) position in the grid.
It renders a single unicode glyph and exposes mouse events that the
parent Board (and ultimately the App) listens to.
"""

from __future__ import annotations

from textual.widgets import Static
from textual.reactive import reactive
from textual.message import Message


class FlowCell(Static):
    """A single cell in the Flow Free grid."""

    # ------------------------------------------------------------------
    # Reactive state
    # ------------------------------------------------------------------
    glyph: reactive[str] = reactive(" ", layout=True)
    color_name: reactive[str | None] = reactive(None, layout=True)
    is_endpoint: reactive[bool] = reactive(False, layout=True)
    is_cursor: reactive[bool] = reactive(False, layout=True)

    # ------------------------------------------------------------------
    # Messages (bubbled to the App)
    # ------------------------------------------------------------------

    class CellMouseDown(Message):
        """Fired when the user presses the mouse button on this cell."""
        def __init__(self, row: int, col: int) -> None:
            super().__init__()
            self.row = row
            self.col = col

    class CellMouseEnter(Message):
        """Fired when the mouse enters this cell (drag detection)."""
        def __init__(self, row: int, col: int) -> None:
            super().__init__()
            self.row = row
            self.col = col

    class CellMouseUp(Message):
        """Fired when the mouse button is released on this cell."""
        def __init__(self, row: int, col: int) -> None:
            super().__init__()
            self.row = row
            self.col = col

    # ------------------------------------------------------------------
    # Construction
    # ------------------------------------------------------------------

    def __init__(self, row: int, col: int, **kwargs: object) -> None:
        super().__init__(" ", **kwargs)  # type: ignore[arg-type]
        self.row = row
        self.col = col
        self.can_focus = False

    # ------------------------------------------------------------------
    # Rendering
    # ------------------------------------------------------------------

    def render(self) -> str:  # type: ignore[override]
        return self.glyph

    def watch_glyph(self, _value: str) -> None:
        self.refresh()

    def watch_color_name(self, value: str | None) -> None:
        # Remove any previous color classes
        for cls in list(self.classes):
            if cls.startswith("color-"):
                self.remove_class(cls)
        if value:
            self.add_class(f"color-{value}")
        self.refresh()

    def watch_is_cursor(self, value: bool) -> None:
        if value:
            self.add_class("cursor")
        else:
            self.remove_class("cursor")
        self.refresh()

    # ------------------------------------------------------------------
    # Mouse events
    # ------------------------------------------------------------------

    def on_mouse_down(self, event: object) -> None:
        event.stop()  # type: ignore[attr-defined]
        self.post_message(self.CellMouseDown(self.row, self.col))

    def on_mouse_move(self, event: object) -> None:
        # on_mouse_move fires only when the mouse moves *within* the widget.
        # We also handle on_enter for entering from outside.
        event.stop()  # type: ignore[attr-defined]
        self.post_message(self.CellMouseEnter(self.row, self.col))

    def on_enter(self, _event: object) -> None:
        self.post_message(self.CellMouseEnter(self.row, self.col))

    def on_mouse_up(self, event: object) -> None:
        event.stop()  # type: ignore[attr-defined]
        self.post_message(self.CellMouseUp(self.row, self.col))

    # ------------------------------------------------------------------
    # Public API used by Board / App
    # ------------------------------------------------------------------

    def update_display(self, glyph: str, color: str | None, is_ep: bool, is_cur: bool = False) -> None:
        """Update visuals without triggering unnecessary refreshes."""
        changed = False
        if self.glyph != glyph:
            self.glyph = glyph
            changed = True
        if self.color_name != color:
            self.color_name = color
            changed = True
        if self.is_endpoint != is_ep:
            self.is_endpoint = is_ep
            changed = True
        if self.is_cursor != is_cur:
            self.is_cursor = is_cur
            changed = True
        if changed:
            self.refresh()
