"""
level_generator.py – Solution-first level generator for Flow Free.

Algorithm (Hamiltonian-Split)
------------------------------
Phase 1  Generate a completely filled N×N grid.
         1. Find a random Hamiltonian path through the grid using
            Warnsdorff's heuristic (greedy: always move to the unvisited
            neighbour with the fewest remaining unvisited neighbours).
            The algorithm is near-linear and rarely fails on grid graphs.
            On tie, one of the tied neighbours is chosen at random using the
            provided RNG, giving randomised variety across seeds.
         2. Randomly split the Hamiltonian path into K contiguous segments
            (one per colour), each at least *min_path* cells long.
            The split guarantees EVERY cell belongs to exactly one segment.

Phase 2  Extract puzzle data.
         The first and last cell of each segment become the visible pair of
         endpoints; every intermediate cell is hidden from the player.

Guarantees by construction:
  - 100 % board coverage — all cells in exactly one segment
  - Zero overlapping paths
  - Each path has length ≥ min_path
"""

from __future__ import annotations

import random
from typing import Optional

COLOR_NAMES: list[str] = [
    "red", "blue", "green", "yellow", "orange",
    "purple", "cyan", "maroon", "pink", "white",
]


# ---------------------------------------------------------------------------
# Phase 1a – Hamiltonian path via Warnsdorff's heuristic (fast, non-recursive)
# ---------------------------------------------------------------------------

def _hamiltonian(size: int, rng: random.Random) -> Optional[list[tuple[int, int]]]:
    """Return a (near-)random Hamiltonian path using Warnsdorff's heuristic.

    Unvisited neighbours are tried in sorted order by degree (ascending),
    with ties broken randomly — so different seeds produce different paths.
    Returns None if stuck (rare on grid graphs; caller retries with new RNG).
    """
    total = size * size
    visited = [[False] * size for _ in range(size)]

    # Try each cell as a potential starting point (in random order) until one
    # yields a complete Hamiltonian path without backtracking.
    starts = [(r, c) for r in range(size) for c in range(size)]
    rng.shuffle(starts)

    for sr, sc in starts:
        visited = [[False] * size for _ in range(size)]
        path: list[tuple[int, int]] = [(sr, sc)]
        visited[sr][sc] = True
        r, c = sr, sc

        while len(path) < total:
            nbrs = [
                (r + dr, c + dc)
                for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1))
                if 0 <= r + dr < size and 0 <= c + dc < size
                and not visited[r + dr][c + dc]
            ]
            if not nbrs:
                break  # stuck — try next starting cell

            # Warnsdorff degree = number of *that neighbour's* unvisited neighbours
            def _degree(nr: int, nc: int) -> int:
                return sum(
                    1 for ddr, ddc in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    if 0 <= nr + ddr < size and 0 <= nc + ddc < size
                    and not visited[nr + ddr][nc + ddc]
                )

            nbrs.sort(key=lambda cell: _degree(*cell))
            min_deg = _degree(*nbrs[0])
            tied = [n for n in nbrs if _degree(*n) == min_deg]
            nr, nc = rng.choice(tied)

            path.append((nr, nc))
            visited[nr][nc] = True
            r, c = nr, nc

        if len(path) == total:
            return path

    return None  # could not find a Hamiltonian path (should not happen on grids)


# ---------------------------------------------------------------------------
# Phase 1b – Random split of the Hamiltonian path into K segments
# ---------------------------------------------------------------------------

def _split(
    path: list[tuple[int, int]],
    num_colors: int,
    min_path: int,
    rng: random.Random,
) -> Optional[list[list[tuple[int, int]]]]:
    """Split *path* into *num_colors* contiguous segments each ≥ *min_path*."""
    n = len(path)
    if n < num_colors * min_path:
        return None

    segments: list[list[tuple[int, int]]] = []
    remaining = path

    for i in range(num_colors - 1):
        left_to_place = num_colors - i - 1
        max_len = len(remaining) - left_to_place * min_path
        if max_len < min_path:
            return None
        length = rng.randint(min_path, max_len)
        segments.append(remaining[:length])
        remaining = remaining[length:]

    if len(remaining) < min_path:
        return None
    segments.append(remaining)
    return segments


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def generate_with_solution(
    size: int = 5,
    num_colors: Optional[int] = None,
    min_path: int = 3,
    max_attempts: int = 500,
    seed: Optional[int] = None,
) -> tuple[
    dict[str, tuple[tuple[int, int], tuple[int, int]]],
    dict[str, list[tuple[int, int]]],
]:
    """Return *(endpoints, paths)* for a freshly generated level.

    *num_colors*  number of colour paths (default: ``size``)
    *endpoints*   maps  color → (start_cell, end_cell)
    *paths*       maps  color → full ordered cell list (the hidden solution)
    """
    if num_colors is None:
        num_colors = size
    if num_colors > len(COLOR_NAMES):
        raise ValueError(f"num_colors exceeds available colours ({len(COLOR_NAMES)})")

    rng = random.Random(seed)
    for _ in range(max_attempts):
        hp = _hamiltonian(size, rng)
        if hp is None:
            continue
        segs = _split(hp, num_colors, min_path, rng)
        if segs is None:
            continue
        paths = {COLOR_NAMES[i]: segs[i] for i in range(num_colors)}
        endpoints = {c: (p[0], p[-1]) for c, p in paths.items()}
        return endpoints, paths

    raise RuntimeError(
        f"Could not generate a {size}×{size} level with {num_colors} colours "
        f"in {max_attempts} attempts"
    )


def generate(
    size: int = 5,
    num_colors: Optional[int] = None,
    min_path: int = 3,
    max_attempts: int = 500,
    seed: Optional[int] = None,
) -> dict[str, tuple[tuple[int, int], tuple[int, int]]]:
    """Return only the endpoints dict (no solution paths)."""
    endpoints, _ = generate_with_solution(
        size=size, num_colors=num_colors, min_path=min_path,
        max_attempts=max_attempts, seed=seed,
    )
    return endpoints


# ---------------------------------------------------------------------------
# CLI  (python -m flow_free.core.level_generator [size] [num_colors] [seed])
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import sys

    _size = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    _nc   = int(sys.argv[2]) if len(sys.argv) > 2 else _size
    _seed = int(sys.argv[3]) if len(sys.argv) > 3 else None

    _endpoints, _paths = generate_with_solution(size=_size, num_colors=_nc, seed=_seed)
    _sym = {c: c[0].upper() for c in _endpoints}

    print(f"\nGenerated {_size}×{_size} level  ({len(_endpoints)} colours)  seed={_seed}\n")

    print("Solution region map:")
    _rmap = [["." for _ in range(_size)] for _ in range(_size)]
    for _c, _path in _paths.items():
        for _r, _col in _path:
            _rmap[_r][_col] = _sym[_c]
    for _row in _rmap:
        print("  " + " ".join(_row))

    print("\nEndpoint grid:")
    _egrid = [["." for _ in range(_size)] for _ in range(_size)]
    for _c, (_a, _b) in _endpoints.items():
        _egrid[_a[0]][_a[1]] = _sym[_c]
        _egrid[_b[0]][_b[1]] = _sym[_c]
    for _row in _egrid:
        print("  " + " ".join(_row))

    print("\nPath lengths:")
    for _c, _path in _paths.items():
        print(f"  {_c:<10} {len(_path):2d}  {_path[0]} → {_path[-1]}")

    print("\n--- level_data.py snippet ---")
    print(f'        "size": {_size},')
    print('        "endpoints": {')
    for _c, (_a, _b) in _endpoints.items():
        print(f'            "{_c}": ({_a}, {_b}),')
    print("        },")

