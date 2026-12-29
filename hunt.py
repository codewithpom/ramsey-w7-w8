"""Search for a red/blue colouring of K_n with no red W7 and no blue W8,
assuming the colouring has a symmetry of prime order P.

usage: python hunt.py P FIXED_POINTS [--workers 4] [--n 20] [--shard 0/1] [--split auto] [--minutes 0]

Finished pieces are saved as they complete, so the same command resumes after Ctrl+C,
a crash or a timeout. See README.md for how it works.
"""
import argparse, ctypes, itertools as it, multiprocessing as mp, os, random, signal, sys, time
from collections import Counter
from pysat.solvers import Solver

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------- finding forbidden wheels in a complete colouring ----------

def wheels_py(n, A, K, rnd):
    """Up to K random forbidden wheels per hub, as (colour, hub, rim)."""
    res = []
    for c in (0, 1):
        L = 6 + c
        nb = [[y for y in range(n) if y != x and A[x][y] == c] for x in range(n)]
        for h in range(n):
            S = set(nb[h])
            if len(S) < L: continue
            ad = {x: [y for y in nb[x] if y in S] for x in S}
            def go(path, used):
                x = path[-1]
                if len(path) == L: return path[0] in ad[x]
                q = ad[x][:]; rnd.shuffle(q)
                for y in q:
                    if y not in used:
                        path.append(y); used.add(y)
                        if go(path, used): return True
                        path.pop(); used.discard(y)
                return False
            for _ in range(K):
                o = list(S); rnd.shuffle(o); hit = False
                for s in o:
                    p = [s]
                    if go(p, {s}): res.append((c, h, p)); hit = True; break
                if not hit: break
    return res

try: lib = None if os.environ.get('PUREPY') else ctypes.CDLL(os.path.join(HERE, 'find.so'))
except OSError: lib = None

def wheels(n, A, rnd):
    if lib is None: return wheels_py(n, A, 6, rnd)
    M = (ctypes.c_int * (n * n))(*[v for r in A for v in r]); out = (ctypes.c_int * (9 * 2 * n * 20))()
    c = lib.wheels(n, M, 20, out)
    return [(out[9*q], out[9*q+1], list(out[9*q+2:9*q+8+out[9*q]])) for q in range(c)]

# ---------- the SAT model ----------

class Search:
    """One variable per orbit of edges. True = blue (1), false = red (0)."""
    def __init__(s, n, f, seed, p=3, preload=0):
        s.n, s.f, s.p, s.b = n, f, p, (n - f) // p
        perm = [p*(x//p) + (x+1) % p if x < p*s.b else x for x in range(n)]
        s.var = {}; s.k = 0
        for i in range(n):
            for j in range(i):
                if (i, j) in s.var: continue
                s.k += 1; a, b = i, j
                while (a, b) not in s.var: s.var[a, b] = s.var[b, a] = s.k; a, b = perm[a], perm[b]
        s.V = [[s.var.get((i, j), 0) for j in range(n)] for i in range(n)]
        s.s = Solver('cadical153'); s.seen = set(); s.top = s.k
        if p <= 3:                                  # each block can be rotated relative to block 0
            for j in range(1, s.b):
                x = [s.var[p*j+d, 0] for d in range(p)]
                for d in range(p-1): s.s.add_clause([x[d], -x[d+1]])
        for q in range(p*s.b + min(f, 2), n-1):     # other fixed points can be permuted: sort them
            s.lex([s.var[q, p*i] for i in range(s.b)], [s.var[q+1, p*i] for i in range(s.b)])
        s.rnd = random.Random(12345)                # same for every worker, so split choices agree
        if preload: s.preload(preload)
        s.weights = sorted(s.seen, key=lambda t: (len(t), t))[:4000]; s.cache = {}
        s.rnd = random.Random(seed)

    def lex(s, X, Y):
        """Clauses for X <= Y in dictionary order."""
        eq = None
        for x, y in zip(X, Y):
            pre = [] if eq is None else [-eq]
            s.s.add_clause(pre + [-x, y]); s.top += 1; e = s.top
            s.s.add_clause(pre + [x, y, e]); s.s.add_clause(pre + [-x, -y, e]); eq = e

    def add(s, c, h, rim):
        """Forbid one wheel: not all of its edges may have colour c."""
        V = s.V; e = {V[h][x] for x in rim} | {V[rim[i]][rim[i-1]] for i in range(len(rim))}
        t = tuple(sorted(-x if c else x for x in e))
        if t not in s.seen: s.seen.add(t); s.s.add_clause(t)

    def preload(s, N):
        """Hill-climb to wheels that use few distinct orbits. Short clauses prune the most."""
        n, V, R = s.n, s.V, s.rnd
        for _ in range(N):
            c = R.randrange(2); L = 6 + c; w = R.sample(range(n), L+1); h, rim = w[0], w[1:]
            size = lambda r: len({V[h][x] for x in r} | {V[r[i]][r[i-1]] for i in range(L)})
            cur = size(rim)
            for _ in range(60):
                i, j = R.randrange(L), R.randrange(n)
                if j == h: continue
                r = rim[:]
                if j in r: k = r.index(j); r[i], r[k] = r[k], r[i]
                else: r[i] = j
                z = size(r)
                if z <= cur: rim, cur = r, z
            if cur <= 8 + c: s.add(c, h, rim)

    def assume(s, cube):
        types, e = cube; g = min(s.f, 2); p = s.p; F = p*s.b; a = []
        for i, t in enumerate(types):
            for bit, v in enumerate([s.var[p*i+1, p*i]] + [s.var[F+q, p*i] for q in range(g)]):
                a.append(v if t >> bit & 1 else -v)
        if g == 2: a.append(s.var[F+1, F] if e else -s.var[F+1, F])
        return a

    def split_vars(s, cube, d):
        """The d most useful undecided edges for this case. Deterministic."""
        if not d: return []
        if (cube, d) in s.cache: return s.cache[cube, d]
        A = set(s.assume(cube)); w = Counter()
        for c in s.weights:
            free = []
            for l in c:
                if l in A: break
                if -l not in A: free.append(l)
            else:
                for l in free: w[abs(l)] += 2.0 ** -len(free)
        rest = [v for v in range(1, s.k+1) if v not in A and -v not in A]
        s.cache = {(cube, d): sorted(rest, key=lambda v: (-w[v], v))[:d]}
        return s.cache[cube, d]

    def solve(s, cube, extra=()):
        """A valid colouring, or None if this case is impossible."""
        a = s.assume(cube) + list(extra); n = s.n
        while True:
            status = s.s.solve(assumptions=a)
            if status is False: return None         # proved impossible
            if status is not True: raise RuntimeError('solver stopped without an answer')   # never count this as done
            val = [0] * (s.k + 1)
            for l in s.s.get_model():
                if 0 < l <= s.k: val[l] = 1
            A = [[0 if i == j else val[s.V[i][j]] for j in range(n)] for i in range(n)]
            W = wheels(n, A, s.rnd)
            if not W: return A
            for w in W: s.add(*w)

def cubes(n, f, p=3):
    """Top-level cases, listing only one of each set of equivalent cases."""
    b = (n - f) // p; g = min(f, 2); out = []
    sw = lambda t: (t & 1) | (t >> 1 & 1) << 2 | (t >> 2 & 1) << 1
    for ms in it.combinations_with_replacement(range(2 ** (1+g)), b):       # blocks can be permuted
        if g == 2 and tuple(sorted(map(sw, ms))) < ms: continue             # two fixed points can be swapped
        for e in ((0, 1) if g == 2 else (0,)): out.append((ms, e))
    out.sort(key=lambda c: sum(abs(sum(t >> k & 1 for t in c[0]) - b/2) for k in range(1+g)))
    return out

# ---------- saved progress ----------
# One line per finished piece: block types | fixed edge | extra decisions (empty = whole case done)

def ckey(c): return ','.join(map(str, c[0])) + '|' + str(c[1])

def load(paths):
    done = set()
    for q in paths:
        if os.path.exists(q):
            for l in open(q):
                h, _, t = l.strip().rpartition('|')
                if h.count('|') == 1: done.add((h, tuple(map(int, t.split()))))
    return done

def covered(done, k, lits): return any((k, lits[:i]) in done for i in range(len(lits) + 1))

def collapse(done):
    """Join X and not-X into their parent, repeatedly."""
    done = set(done)
    for d in range(max((len(l) for _, l in done), default=0), 0, -1):
        for k, l in [x for x in done if len(x[1]) == d]:
            if (k, l) in done and (k, l[:-1] + (-l[-1],)) in done:
                done -= {(k, l), (k, l[:-1] + (-l[-1],))}; done.add((k, l[:-1]))
    return {(k, l) for k, l in done if not covered(done, k, l[:-1]) or not l}

def line(x): return x[0] + '|' + ' '.join(map(str, x[1]))

def results_file(n, p, f): return os.path.join(HERE, 'results', f'n{n}_p{p}_f{f}.txt')

# ---------- running ----------

PRELOAD = 60000

def worker(n, f, p, d, seed, done, q, r):
    signal.signal(signal.SIGINT, signal.SIG_IGN)    # only the main process reacts to Ctrl+C; it then ends the workers
    S = Search(n, f, seed, p, PRELOAD)
    while True:
        job = q.get()
        if job is None: return
        c, idx = job; v = S.split_vars(c, d)
        lits = tuple(x if idx >> (len(v)-1-i) & 1 else -x for i, x in enumerate(v))
        if idx >= 1 << len(v) or covered(done, ckey(c), lits): r.put((None, None, 0)); continue
        t = time.time(); A = S.solve(c, lits); r.put(((ckey(c), lits), A, time.time() - t))

def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('p', type=int); a.add_argument('f', type=int)
    a.add_argument('--workers', type=int, default=os.cpu_count() or 1); a.add_argument('--n', type=int, default=20)
    a.add_argument('--shard', default='0/1'); a.add_argument('--split', default='auto')
    a.add_argument('--minutes', type=float, default=0, help='stop cleanly after this long (0 = no limit)')
    o = a.parse_args(); n, p, f = o.n, o.p, o.f; sh, tot = map(int, o.shard.split('/'))
    if p < 2 or any(p % x == 0 for x in range(2, p)): sys.exit('P must be prime')
    if not 0 <= f < n or (n - f) % p: sys.exit('n - FIXED_POINTS must be a positive multiple of P')
    cs = cubes(n, f, p)
    if o.split == 'auto':                           # aim for a few thousand pieces or more
        d = 3 if len(cs) > 1000 else 5 if len(cs) > 300 else 8 if len(cs) > 40 else 10
    else: d = int(o.split)
    log = os.path.join(HERE, f'done_n{n}_p{p}_f{f}_s{sh}of{tot}.txt')
    done = load([results_file(n, p, f), log])
    whole = {k for k, l in done if not l}
    # neighbouring pieces go to different shards, but each shard keeps its pieces of a case together
    jobs = [(c, x) for i, c in enumerate(cs) if ckey(c) not in whole for x in range(1 << d) if (i + x) % tot == sh]
    print(f'{len(cs)} cases ({len(whole)} finished), {len(jobs)} pieces to look at here, split {d}, '
          f'{o.workers} workers, finder {"C++" if lib else "Python"}', flush=True)
    q, r = mp.Queue(), mp.Queue()
    for j in jobs: q.put(j)
    for _ in range(o.workers): q.put(None)
    P = [mp.Process(target=worker, args=(n, f, p, d, i, done, q, r), daemon=True) for i in range(o.workers)]
    for z in P: z.start()
    t0 = last = time.time(); k = new = 0
    try:
        with open(log, 'a') as out:
            while k < len(jobs):
                if o.minutes and time.time() - t0 > 60 * o.minutes: raise KeyboardInterrupt
                try: key, A, dt = r.get(timeout=5)
                except Exception:
                    if any(z.exitcode not in (None, 0) for z in P): sys.exit('a worker stopped unexpectedly')
                    key = A = None; dt = -1
                if dt >= 0: k += 1
                if A:
                    fn = os.path.join(HERE, f'FOUND_n{n}.txt')
                    with open(fn, 'w') as w:
                        w.write('\n'.join(''.join('-' if i == j else str(A[i][j]) for j in range(n)) for i in range(n)) + '\n')
                    print(f'*** FOUND a colouring! Now run: python check.py {os.path.basename(fn)}', flush=True)
                    for z in P: z.terminate()
                    return
                if key: out.write(line(key) + '\n'); out.flush(); new += 1
                if time.time() - last > 60:
                    last = time.time(); print(f'{k}/{len(jobs)} pieces, {new} new, {(last-t0)/60:.0f} min', flush=True)
        print(f'FINISHED shard {sh}/{tot}: every piece for n={n}, order {p}, {f} fixed points is ruled out.')
    except KeyboardInterrupt:
        for z in P: z.terminate()
        print(f'Stopped after {new} new pieces. Run the same command to resume.')

if __name__ == '__main__': main()
