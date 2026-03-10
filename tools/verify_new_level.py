endpoints = {
    'blue':   ((0, 0), (4, 2)),
    'red':    ((0, 3), (3, 1)),
    'yellow': ((1, 3), (2, 2)),
    'orange': ((0, 4), (3, 2)),
    'green':  ((3, 4), (4, 3)),
}
solution = {
    'blue':   [(0,0),(1,0),(2,0),(3,0),(4,0),(4,1),(4,2)],
    'red':    [(0,3),(0,2),(0,1),(1,1),(2,1),(3,1)],
    'yellow': [(1,3),(1,2),(2,2)],
    'orange': [(0,4),(1,4),(2,4),(2,3),(3,3),(3,2)],
    'green':  [(3,4),(4,4),(4,3)],
}
covered = set()
for c, path in solution.items():
    ep_a, ep_b = endpoints[c]
    assert path[0] in (ep_a, ep_b) and path[-1] in (ep_a, ep_b), f'{c}: endpoints mismatch'
    for i in range(len(path) - 1):
        r1, c1 = path[i]; r2, c2 = path[i+1]
        assert abs(r1-r2) + abs(c1-c2) == 1, f'{c}: non-adjacent step at index {i}'
    for cell in path:
        assert cell not in covered, f'Overlap at {cell}'
        covered.add(cell)
assert len(covered) == 25, f'Only {len(covered)} cells covered'
print('Solution valid: 25/25 cells, no overlaps, all adjacent, endpoints correct')
for c, path in solution.items():
    print(f'  {c:<8} len={len(path)}  {path[0]} -> {path[-1]}')
