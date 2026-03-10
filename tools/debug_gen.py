"""Debug: see what the generator is actually producing."""
import sys
sys.path.insert(0, '/Users/tora/Projeler/swe-projects/flow')
from flow_free.core.level_generator import generate_with_solution

counts = {}
for seed in range(200):
    try:
        eps, paths = generate_with_solution(size=5, min_path=3, max_colors=10, max_attempts=500, seed=seed)
        n = len(paths)
        lens = sorted([len(p) for p in paths.values()], reverse=True)
        counts.setdefault(n, []).append((seed, lens))
    except RuntimeError:
        counts.setdefault(0, []).append((seed, []))

for n in sorted(counts):
    examples = counts[n][:3]
    print(f"{n} colors: {len(counts[n])} seeds  e.g. {examples}")
