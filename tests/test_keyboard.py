"""Keyboard, new level, and full-coverage win-condition tests."""
import sys
sys.path.insert(0, '/Users/tora/Projeler/swe-projects/flow')

from flow_free.core.level_data import LEVELS, DEFAULT_LEVEL
from flow_free.core.game_state import GameState

level = LEVELS[DEFAULT_LEVEL]
state = GameState(size=level['size'], endpoints=level['endpoints'])
print('Grid size:', state.size)
assert state.size == 5, f'Expected 5×5 grid, got {state.size}'
print('Colors:', list(level['endpoints'].keys()))
for color, (a, b) in level['endpoints'].items():
    print(f'  {color}: {a} -> {b}')

# --- Verify all endpoints are distinct cells (no overlap) ---
all_ep_cells = []
for c, (a, b) in level['endpoints'].items():
    assert a != b, f'{c}: both endpoints are the same cell!'
    all_ep_cells.extend([a, b])
assert len(set(all_ep_cells)) == len(all_ep_cells), 'Two colors share an endpoint!'
print('All endpoints distinct: OK')

# --- Cursor starts at (0,0) which is the Blue endpoint ---
assert state.cursor_row == 0 and state.cursor_col == 0

# --- Boundary clamping: can't go above row 0 ---
for _ in range(5):
    state.keyboard_move(-1, 0)
assert state.cursor_row == 0, f'should clamp at row 0, got {state.cursor_row}'

# --- Boundary clamping: can't go left of col 0 ---
for _ in range(5):
    state.keyboard_move(0, -1)
assert state.cursor_col == 0, f'should clamp at col 0, got {state.cursor_col}'

# --- Boundary clamping: can't go past last col ---
for _ in range(10):
    state.keyboard_move(0, 1)
assert state.cursor_col == 4, f'should clamp at col 4, got {state.cursor_col}'
for _ in range(4):
    state.keyboard_move(0, -1)
assert state.cursor_col == 0
print('Boundary clamping: OK')

# --- Select blue endpoint at (0,0) ---
result = state.keyboard_select()
assert result is True
assert state.is_drawing
assert state.current_color == 'blue'
print('keyboard_select on endpoint: OK')

# --- Extend path down: (0,0)→(1,0)→(2,0) ---
state.keyboard_move(1, 0)  # (1,0)
state.keyboard_move(1, 0)  # (2,0)
assert state.paths['blue'] == [(0,0),(1,0),(2,0)], state.paths['blue']
print('Path extension via arrows: OK')

# --- Backtrack: move up to (1,0) ---
state.keyboard_move(-1, 0)  # (1,0) — step back
assert state.paths['blue'] == [(0,0),(1,0)], state.paths['blue']
print('Backtrack: OK')

# --- Cancel stops drawing ---
state.stop_draw()
assert not state.is_drawing
print('stop_draw: OK')

# --- Reset restores cursor to (0,0) ---
state.reset()
assert state.cursor_row == 0 and state.cursor_col == 0
assert all(p == [] for p in state.paths.values())
print('Reset: OK')

# --- Verify full solution fills all 25 cells ---
solution = {
    'blue':   [(0,0),(1,0),(2,0),(3,0),(4,0),(4,1),(4,2)],
    'red':    [(0,3),(0,2),(0,1),(1,1),(2,1),(3,1)],
    'yellow': [(1,3),(1,2),(2,2)],
    'orange': [(0,4),(1,4),(2,4),(2,3),(3,3),(3,2)],
    'green':  [(3,4),(4,4),(4,3)],
}
for color, path in solution.items():
    state.paths[color] = path

# All 25 cells covered?
covered = set()
for path in state.paths.values():
    covered.update(path)
assert len(covered) == 25, f'Solution only covers {len(covered)} cells!'
print(f'Solution covers all {len(covered)} cells: OK')

# No overlaps?
total_cells = sum(len(p) for p in state.paths.values())
assert total_cells == 25, f'Overlap detected: {total_cells} total path cells for 25 grid cells'
print('No overlapping cells in solution: OK')

# Mark completed (endpoints are at start/end of each path)
for color, path in solution.items():
    ep_a, ep_b = level['endpoints'][color]
    assert path[0] in (ep_a, ep_b) and path[-1] in (ep_a, ep_b), \
        f'{color}: path does not start/end at its endpoints!'
print('All paths start and end at correct endpoints: OK')

# Adjacency check: every consecutive pair in each solution path is adjacent
for color, path in solution.items():
    for i in range(len(path)-1):
        r1,c1 = path[i]
        r2,c2 = path[i+1]
        assert abs(r1-r2)+abs(c1-c2) == 1, \
            f'{color}: non-adjacent step {path[i]}->{path[i+1]}'
print('All solution steps are adjacent: OK')

# Win condition fires
assert state.is_solved(), 'is_solved() should return True for the verified solution!'
print('is_solved() returns True for complete solution: OK')

# --- CSS parse check ---
from textual.css.parse import parse as css_parse
with open('/Users/tora/Projeler/swe-projects/flow/flow_free/styles/main.tcss') as f:
    src = f.read()
rules = list(css_parse('', src, ('main.tcss', None)))
print(f'CSS OK — {len(rules)} rule sets parsed')

print('\n=== ALL TESTS PASSED ===')
