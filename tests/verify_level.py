"""Verify the hardcoded 5×5 level."""
import sys
sys.path.insert(0, '/Users/tora/Projeler/swe-projects/flow')

solution = {
    'blue':   [(0,0),(1,0),(2,0),(3,0),(4,0),(4,1),(4,2)],
    'red':    [(0,3),(0,2),(0,1),(1,1),(2,1),(3,1)],
    'yellow': [(1,3),(1,2),(2,2)],
    'orange': [(0,4),(1,4),(2,4),(2,3),(3,3),(3,2)],
    'green':  [(3,4),(4,4),(4,3)],
}

# Coverage
covered: set = set()
for path in solution.values():
    for cell in path:
        assert cell not in covered, f"Overlap at {cell}!"
        covered.add(cell)
assert len(covered) == 25, f"Only {len(covered)} cells covered!"
print("Coverage: 25/25 OK")

# Adjacency
for color, path in solution.items():
    for i in range(len(path) - 1):
        r1, c1 = path[i]; r2, c2 = path[i + 1]
        assert abs(r1-r2)+abs(c1-c2) == 1, f"{color}: {path[i]}->{path[i+1]} not adjacent!"
print("Adjacency: all OK")

endpoints = {c: (p[0], p[-1]) for c, p in solution.items()}

# Endpoint grid
symbols = {'red': 'R', 'blue': 'B', 'green': 'G', 'yellow': 'Y', 'orange': 'O'}
print("\nEndpoint grid:")
print("     0  1  2  3  4")
egrid = [['.' for _ in range(5)] for _ in range(5)]
for c, (a, b) in endpoints.items():
    egrid[a[0]][a[1]] = symbols[c]
    egrid[b[0]][b[1]] = symbols[c]
for r, row in enumerate(egrid):
    print(f"Row {r}:  {'  '.join(row)}")

print("\nSolution region map:")
rmap = [['.' for _ in range(5)] for _ in range(5)]
for c, path in solution.items():
    for r, col in path:
        rmap[r][col] = symbols[c]
for row in rmap:
    print(' '.join(row))

# GameState check
from flow_free.core.game_state import GameState
state = GameState(size=5, endpoints=endpoints)
for color, path in solution.items():
    state.paths[color] = path
assert state.is_solved(), "is_solved() should return True!"
print("\nis_solved() = True: OK")
print("\n=== LEVEL DESIGN VERIFIED ===")
