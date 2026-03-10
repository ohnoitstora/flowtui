"""
game_state.py – Pure logic layer for Flow Free.

No Textual imports here; this module is framework-agnostic so it can be
unit-tested in isolation.
"""

from __future__ import annotations

from typing import Optional


# ---------------------------------------------------------------------------
# Box-drawing helpers
# ---------------------------------------------------------------------------

# Direction vectors
DIRS: dict[str, tuple[int, int]] = {
    "up":    (-1,  0),
    "down":  ( 1,  0),
    "left":  ( 0, -1),
    "right": ( 0,  1),
}

# Reverse of each direction
REVERSE: dict[str, str] = {
    "up": "down", "down": "up",
    "left": "right", "right": "left",
}

# Map (entry_direction, exit_direction) → box-drawing glyph.
# "entry" is where we came FROM (the direction of the previous cell),
# "exit"  is where we are going NEXT.
_PIPE_CHARS: dict[tuple[str, str], str] = {
    # Straight
    ("left",  "right"): "━",
    ("right", "left"):  "━",
    ("up",    "down"):  "┃",
    ("down",  "up"):    "┃",
    # Corners
    ("down",  "right"): "┏",
    ("right", "down"):  "┏",
    ("down",  "left"):  "┓",
    ("left",  "down"):  "┓",
    ("up",    "right"): "┗",
    ("right", "up"):    "┗",
    ("up",    "left"):  "┛",
    ("left",  "up"):    "┛",
}


def pipe_char(from_dir: Optional[str], to_dir: Optional[str]) -> str:
    """Return the appropriate box-drawing character for a pipe segment.

    *from_dir* is the direction we arrived FROM (i.e., the previous cell
    relative to this one), *to_dir* is the direction we leave TO.

    If either direction is None (the cell is the only cell or an endpoint
    without a neighbour) we fall back to a dot.
    """
    if from_dir is None and to_dir is None:
        return "◉"
    if from_dir is None:
        # Only an exit direction – start of path (endpoint cell has no prev)
        return "◉"
    if to_dir is None:
        # Only an entry direction – end of path (endpoint cell has no next)
        return "◉"
    return _PIPE_CHARS.get((from_dir, to_dir), "┼")


def direction_between(src: tuple[int, int], dst: tuple[int, int]) -> str:
    """Return the cardinal direction string from *src* to *dst*."""
    dr = dst[0] - src[0]
    dc = dst[1] - src[1]
    if dr == -1 and dc == 0:
        return "up"
    if dr == 1 and dc == 0:
        return "down"
    if dr == 0 and dc == -1:
        return "left"
    if dr == 0 and dc == 1:
        return "right"
    raise ValueError(f"Non-adjacent cells: {src} → {dst}")


# ---------------------------------------------------------------------------
# GameState
# ---------------------------------------------------------------------------

class GameState:
    """
    Tracks the complete logical state of a single Flow Free game.

    Attributes
    ----------
    size : int
        Side length of the square grid.
    endpoints : dict[str, tuple[tuple[int,int], tuple[int,int]]]
        Fixed endpoint pairs keyed by color name.
    paths : dict[str, list[tuple[int,int]]]
        Current pipe path for each color (ordered list of (row, col)).
    is_drawing : bool
        True while the user is drawing (mouse drag or keyboard move).
    current_color : str | None
        The color being drawn right now.
    cursor_row : int
        Keyboard cursor row (0-indexed).
    cursor_col : int
        Keyboard cursor column (0-indexed).
    """

    def __init__(
        self,
        size: int,
        endpoints: dict[str, tuple[tuple[int, int], tuple[int, int]]],
    ) -> None:
        self.size = size
        self.endpoints: dict[str, tuple[tuple[int, int], tuple[int, int]]] = endpoints
        self.paths: dict[str, list[tuple[int, int]]] = {c: [] for c in endpoints}
        self.is_drawing: bool = False
        self.current_color: Optional[str] = None
        # Keyboard cursor — starts at top-left
        self.cursor_row: int = 0
        self.cursor_col: int = 0

    # ------------------------------------------------------------------
    # Query helpers
    # ------------------------------------------------------------------

    def is_endpoint(self, row: int, col: int) -> Optional[str]:
        """Return the color if (row, col) is an endpoint, else None."""
        for color, (a, b) in self.endpoints.items():
            if (row, col) in (a, b):
                return color
        return None

    def color_at(self, row: int, col: int) -> Optional[str]:
        """Return the color whose path currently occupies (row, col), or None."""
        for color, path in self.paths.items():
            if (row, col) in path:
                return color
        return None

    def is_completed_color(self, color: str) -> bool:
        """True if the path for *color* connects both its endpoints."""
        path = self.paths[color]
        if len(path) < 2:
            return False
        a, b = self.endpoints[color]
        return (path[0] in (a, b)) and (path[-1] in (a, b))

    def is_solved(self) -> bool:
        """True when every color is completed and every cell is filled."""
        if not all(self.is_completed_color(c) for c in self.endpoints):
            return False
        # All cells must be occupied
        covered: set[tuple[int, int]] = set()
        for path in self.paths.values():
            covered.update(path)
        return len(covered) == self.size * self.size

    # ------------------------------------------------------------------
    # Drawing control
    # ------------------------------------------------------------------

    def start_draw(self, row: int, col: int) -> bool:
        """
        Initiate a drag from (row, col).

        Rules:
        - Cell must be an endpoint *or* already part of an existing path.
        - If it's in the middle of a path, truncate the path at that cell.
        - Returns True if drawing was started successfully.
        """
        # Check if it's an endpoint
        ep_color = self.is_endpoint(row, col)
        if ep_color is not None:
            # Restart: clear the path and begin from this endpoint
            self.paths[ep_color] = [(row, col)]
            self.is_drawing = True
            self.current_color = ep_color
            return True

        # Check if it's on an existing path
        existing_color = self.color_at(row, col)
        if existing_color is not None:
            path = self.paths[existing_color]
            idx = path.index((row, col))
            # Truncate path to this cell (inclusive)
            self.paths[existing_color] = path[: idx + 1]
            self.is_drawing = True
            self.current_color = existing_color
            return True

        return False

    def extend_draw(self, row: int, col: int) -> list[str]:
        """
        Attempt to extend the current path to (row, col).

        Returns a list of color names whose visual representation changed,
        so callers can refresh only those cells.

        Precondition: is_drawing is True and current_color is set.
        """
        if not self.is_drawing or self.current_color is None:
            return []

        color = self.current_color
        path = self.paths[color]

        if not path:
            return []

        last = path[-1]

        # Must be adjacent (no diagonals)
        if not self._is_adjacent(last, (row, col)):
            return []

        changed: list[str] = []

        # --- Backtracking: dragging onto our own previous cell ---
        if len(path) >= 2 and (row, col) == path[-2]:
            path.pop()
            self.paths[color] = path
            changed.append(color)
            return changed

        # --- Cell already in our own path (not the immediate prev) ---
        if (row, col) in path:
            idx = path.index((row, col))
            self.paths[color] = path[: idx + 1]
            changed.append(color)
            return changed

        # --- Cell occupied by a DIFFERENT color ---
        occupant = self.color_at(row, col)
        if occupant is not None and occupant != color:
            # Sever that path at the entry point
            occ_path = self.paths[occupant]
            idx = occ_path.index((row, col))
            self.paths[occupant] = occ_path[:idx]
            changed.append(occupant)
            # Now the cell is free; fall through to append below

        # --- Check if we're stepping onto the matching endpoint → complete ---
        ep_a, ep_b = self.endpoints[color]
        path_start = path[0]
        # The "other" endpoint we haven't started from
        other_ep = ep_b if path_start == ep_a else ep_a

        path.append((row, col))
        changed.append(color)

        if (row, col) == other_ep:
            # Path is complete; stop drawing
            self.is_drawing = False
            self.current_color = None

        return changed

    def stop_draw(self) -> None:
        """End the drag operation without completing the path."""
        self.is_drawing = False
        self.current_color = None

    # ------------------------------------------------------------------
    # Keyboard cursor control
    # ------------------------------------------------------------------

    def keyboard_select(self) -> bool:
        """
        Press Enter/Space on the current cursor cell.

        - If not drawing: start drawing from the cursor cell (same rules as
          start_draw).
        - If drawing: try to extend the path to the cursor cell, then stop
          if the path completed; or if the cursor is not adjacent, stop
          drawing without completing.
        Returns True if state changed visually.
        """
        row, col = self.cursor_row, self.cursor_col
        if not self.is_drawing:
            return self.start_draw(row, col)
        else:
            # Confirm / stop at current position
            self.stop_draw()
            return True

    def keyboard_move(self, dr: int, dc: int) -> list[str]:
        """
        Move the cursor by (dr, dc) and, when drawing, extend the path.

        Returns list of changed colors for board refresh (may be empty).
        """
        new_row = max(0, min(self.size - 1, self.cursor_row + dr))
        new_col = max(0, min(self.size - 1, self.cursor_col + dc))
        self.cursor_row = new_row
        self.cursor_col = new_col

        if self.is_drawing:
            return self.extend_draw(new_row, new_col)
        return []

    def reset(self) -> None:
        """Clear all paths and stop drawing."""
        self.paths = {c: [] for c in self.endpoints}
        self.is_drawing = False
        self.current_color = None
        self.cursor_row = 0
        self.cursor_col = 0

    # ------------------------------------------------------------------
    # Visual helpers
    # ------------------------------------------------------------------

    def glyph_for_cell(self, row: int, col: int) -> tuple[Optional[str], str]:
        """
        Return (color, glyph) for the cell at (row, col).

        *color* is None if the cell is empty.
        *glyph* is the unicode character to render.
        """
        for color, path in self.paths.items():
            if (row, col) not in path:
                continue
            idx = path.index((row, col))
            n = len(path)

            # Determine entry and exit directions
            from_dir: Optional[str] = None
            to_dir: Optional[str] = None

            if idx > 0:
                from_dir = direction_between(path[idx - 1], path[idx])
                # "from_dir" in the context of pipe_char is: the direction we
                # arrived FROM, i.e., the direction of the *previous* cell
                # relative to this one — which is the reverse of the vector.
                from_dir = REVERSE[from_dir]

            if idx < n - 1:
                to_dir = direction_between(path[idx], path[idx + 1])

            return color, pipe_char(from_dir, to_dir)

        return None, " "

    # ------------------------------------------------------------------
    # Private
    # ------------------------------------------------------------------

    @staticmethod
    def _is_adjacent(a: tuple[int, int], b: tuple[int, int]) -> bool:
        return abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1
