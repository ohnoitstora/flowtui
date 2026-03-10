"""
Level data for Flow Free.

Each level entry maps a color name to a tuple of two (row, col) coordinates:
  (start_endpoint, end_endpoint)

Grid is 0-indexed from top-left.

Level 1 — 5×5 "Full Grid"
  5 colours, 25 cells total.
  Mathematically proven to require 100% board fill to solve.

Endpoint grid (R=red, B=blue, G=green, Y=yellow, O=orange, .=empty):
    Col: 0  1  2  3  4
Row 0:   B  .  .  R  O
Row 1:   .  .  .  Y  .
Row 2:   .  .  Y  .  .
Row 3:   .  R  O  .  G
Row 4:   .  .  B  G  .

Verified solution — fills all 25 cells, no overlaps:
  Blue   (7): (0,0)→(1,0)→(2,0)→(3,0)→(4,0)→(4,1)→(4,2)
  Red    (6): (0,3)→(0,2)→(0,1)→(1,1)→(2,1)→(3,1)
  Yellow (3): (1,3)→(1,2)→(2,2)
  Orange (6): (0,4)→(1,4)→(2,4)→(2,3)→(3,3)→(3,2)
  Green  (3): (3,4)→(4,4)→(4,3)
"""

LEVELS: dict[str, dict] = {
    "level_1": {
        "size": 5,
        "endpoints": {
            "blue":   ((0, 0), (4, 2)),
            "red":    ((0, 3), (3, 1)),
            "yellow": ((1, 3), (2, 2)),
            "orange": ((0, 4), (3, 2)),
            "green":  ((3, 4), (4, 3)),
        },
    },
}

# The level used at startup
DEFAULT_LEVEL = "level_1"
