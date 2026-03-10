"""Integration smoke test."""
import sys
sys.path.insert(0, '/Users/tora/Projeler/swe-projects/flow')

from flow_free.app import FlowFreeApp
from flow_free.core.level_data import LEVELS, DEFAULT_LEVEL
from flow_free.core.game_state import GameState
from flow_free.ui.board import FlowBoard
from flow_free.ui.cell import FlowCell

# Verify message handler names match expectations
down_msg = FlowCell.CellMouseDown(2, 3)
enter_msg = FlowCell.CellMouseEnter(2, 3)
up_msg = FlowCell.CellMouseUp(2, 3)
print('CellMouseDown handler:', down_msg.handler_name)
print('CellMouseEnter handler:', enter_msg.handler_name)
print('CellMouseUp handler:', up_msg.handler_name)

# Verify these match methods in FlowFreeApp
app_methods = [m for m in dir(FlowFreeApp) if m.startswith('on_flow_cell')]
print('App handlers:', app_methods)

assert 'on_flow_cell_cell_mouse_down' in app_methods
assert 'on_flow_cell_cell_mouse_enter' in app_methods
assert 'on_flow_cell_cell_mouse_up' in app_methods

# Sanity check glyph for multi-cell path
level = LEVELS[DEFAULT_LEVEL]
state = GameState(size=level['size'], endpoints=level['endpoints'])
state.start_draw(0, 0)   # red at (0,0)
state.extend_draw(0, 1)
state.extend_draw(0, 2)
state.extend_draw(1, 2)

expected = {
    (0, 0): '◉',   # endpoint (start), right exit only
    (0, 1): '━',   # left entry, right exit
    (0, 2): '┓',   # left entry, down exit
    (1, 2): '◉',   # up entry, no exit (tip)
}
for pos, exp_glyph in expected.items():
    color, glyph = state.glyph_for_cell(*pos)
    print(f'  {pos}: color={color} glyph={repr(glyph)}  (expected {repr(exp_glyph)})')
    assert glyph == exp_glyph, f"At {pos}: expected {repr(exp_glyph)}, got {repr(glyph)}"

# Test cut mechanic
state2 = GameState(size=level['size'], endpoints=level['endpoints'])
state2.start_draw(0, 0)   # draw red right along row 0
state2.extend_draw(0, 1)
state2.extend_draw(0, 2)
state2.extend_draw(0, 3)

state2.stop_draw()

# Now draw blue, which starts at (0,3)
state2.start_draw(0, 3)   # blue starts at (0,3)
state2.extend_draw(0, 2)  # cut into red's path cell
# Red path should be severed at (0,2)
print('Red path after blue cuts it:', state2.paths['red'])
assert (0, 3) not in state2.paths['red'], "red should be severed before (0,3)"

# Test win condition with a trivial 1x1 state – not really possible, use manual
state3 = GameState(size=2, endpoints={'red': ((0,0),(1,1))})
state3.start_draw(0, 0)
state3.extend_draw(0, 1)
state3.extend_draw(1, 1)
assert state3.is_completed_color('red')
# Not solved because not all cells covered
assert not state3.is_solved()

# Cover remaining cell
state3.stop_draw()
state3.paths['red'] = [(0,0),(0,1),(1,1)]  # manually set – bypasses adjacency check
# Still not solved: (1,0) uncovered
assert not state3.is_solved()
state3.paths['red'] = [(0,0),(1,0),(1,1)]
# Now covers (0,0),(1,0),(1,1) – still missing (0,1)
assert not state3.is_solved()
state3.paths['red'] = [(0,0),(0,1),(1,1),(1,0)]  # all 4 cells, but path doesn't end at endpoint b
# (1,0) is not an endpoint so not "completed"
# Reset to proper
state3.paths['red'] = [(0,0),(0,1),(1,1)]
# 2x2 → need 4 cells but only 3 here, so not solved
assert not state3.is_solved(), "should not be solved with only 3/4 cells"

print('\nAll integration tests passed!')
