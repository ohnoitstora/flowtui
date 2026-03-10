"""Find a 5×5 seed that produces 5 colours with balanced path lengths."""
import sys
sys.path.insert(0, '/Users/tora/Projeler/swe-projects/flow')

from flow_free.core.level_generator import generate_with_solution

TARGET_COLORS = 5
TARGET_SIZE   = 5
MIN_PATH      = 3

best = None
best_score = -1

for seed in range(5000):
    try:
        eps, paths = generate_with_solution(
            size=TARGET_SIZE,
            num_colors=TARGET_COLORS,
            min_path=MIN_PATH,
            max_attempts=50,
            seed=seed,
        )
    except RuntimeError:
        continue

    lens = sorted([len(p) for p in paths.values()], reverse=True)
    if sum(lens) != TARGET_SIZE * TARGET_SIZE:
        continue

    # Prefer: max path ≤ 12, min path ≥ 3, low variance
    if lens[0] > 12 or lens[-1] < 3:
        continue

    # Count total direction changes (turns) across all paths — more is better
    def turns(path):
        t = 0
        for i in range(1, len(path) - 1):
            dr1 = path[i][0] - path[i-1][0]
            dc1 = path[i][1] - path[i-1][1]
            dr2 = path[i+1][0] - path[i][0]
            dc2 = path[i+1][1] - path[i][1]
            if (dr1, dc1) != (dr2, dc2):
                t += 1
        return t

    total_turns = sum(turns(p) for p in paths.values())

    mean = (TARGET_SIZE ** 2) / TARGET_COLORS
    variance = sum((l - mean) ** 2 for l in lens) / TARGET_COLORS
    # Score: minimise variance, maximise turns
    score = -variance + total_turns * 0.5

    if score > best_score:
        best_score = score
        best = (seed, eps, paths, lens)

if best is None:
    print("No valid level found.")
    sys.exit(1)

seed, endpoints, paths, lens = best
sym = {c: c[0].upper() for c in endpoints}
print(f"Best seed: {seed}  colours: {len(paths)}  lengths: {lens}  variance: {-best_score:.2f}\n")

print("Solution region map:")
rmap = [['.' for _ in range(TARGET_SIZE)] for _ in range(TARGET_SIZE)]
for c, path in paths.items():
    for r, col in path:
        rmap[r][col] = sym[c]
for row in rmap:
    print('  ' + ' '.join(row))

print("\nEndpoint grid:")
egrid = [['.' for _ in range(TARGET_SIZE)] for _ in range(TARGET_SIZE)]
for c, (a, b) in endpoints.items():
    egrid[a[0]][a[1]] = sym[c]
    egrid[b[0]][b[1]] = sym[c]
for row in egrid:
    print('  ' + ' '.join(row))

print("\nPath details:")
for c, path in paths.items():
    print(f"  {c:<10} len={len(path):2d}  {path[0]} → {path[-1]}  {path}")

print("\n--- level_data.py snippet ---")
print('        "size": 5,')
print('        "endpoints": {')
for c, (a, b) in endpoints.items():
    print(f'            "{c}": ({a}, {b}),')
print('        },')


if best is None:
    print("No valid level found – try relaxing constraints.")
    sys.exit(1)

seed, endpoints, paths, lens = best
sym = {c: c[0].upper() for c in endpoints}
print(f"Best seed: {seed}  colours: {len(paths)}  lengths: {lens}  variance: {-best_score:.2f}\n")

print("Solution region map:")
rmap = [['.' for _ in range(TARGET_SIZE)] for _ in range(TARGET_SIZE)]
for c, path in paths.items():
    for r, col in path:
        rmap[r][col] = sym[c]
for row in rmap:
    print('  ' + ' '.join(row))

print("\nEndpoint grid:")
egrid = [['.' for _ in range(TARGET_SIZE)] for _ in range(TARGET_SIZE)]
for c, (a, b) in endpoints.items():
    egrid[a[0]][a[1]] = sym[c]
    egrid[b[0]][b[1]] = sym[c]
for row in egrid:
    print('  ' + ' '.join(row))

print("\nPath details:")
for c, path in paths.items():
    print(f"  {c:<10} len={len(path):2d}  {path[0]} → {path[-1]}  {path}")

print("\n--- level_data.py snippet ---")
print('        "size": 5,')
print('        "endpoints": {')
for c, (a, b) in endpoints.items():
    print(f'            "{c}": ({a}, {b}),')
print('        },')
