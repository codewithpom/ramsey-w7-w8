"""usage: python merge.py N P FIXED_POINTS FILES...   Merge progress files into results/. Exit 0 if finished, 3 if not."""
import os, sys
from hunt import collapse, cubes, ckey, line, load, results_file
n, p, f = map(int, sys.argv[1:4]); out = results_file(n, p, f)
done = collapse(load([out] + sys.argv[4:])); names = {ckey(c) for c in cubes(n, f, p)}
bad = {k for k, _ in done} - names
if bad: sys.exit(f'progress for unknown cases: {sorted(bad)[:3]}')
os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out, 'w') as w: w.writelines(line(x) + '\n' for x in sorted(done))
full = sum(1 for _, l in done if not l)
print(f'n={n} order {p}, {f} fixed points: {full} of {len(names)} cases ruled out, {len(done)-full} loose pieces')
sys.exit(0 if full == len(names) else 3)
