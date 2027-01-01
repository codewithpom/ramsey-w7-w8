# Is R(W7, W8) equal to 20 or 21?

A small open problem in Ramsey theory, attacked in public with a SAT solver.
The code is short and commented so you can learn from it, check it, or beat it.

**Status (29 December 2026): computer proof that R(W7, W8) = 20, waiting for outside review.**
No colouring of the lines between 20 points avoids both a red W7 and a blue W8. No symmetry is assumed.
Two separately written programs with different SAT solvers each ruled out all 205812 cases. The argument, code, checks and results are in
[`gluing/`](gluing/README.md). Both programs and the argument were written by Claude (an AI), and nobody outside this project has checked them yet.
The symmetric searches below came first and are kept as a record; the gluing result covers them.

## The problem

The wheel W_n is a ring of n-1 points plus a hub joined to all of them.
W7 has a ring of 6. W8 has a ring of 7.

Take N points, join every pair, and colour each line red or blue. R(W7, W8) is the smallest N
for which every colouring contains a red W7 or a blue W8.

It is known that 20 <= R(W7, W8) <= 21, so one question is left:

> Can the 190 lines between 20 points be coloured with no red W7 and no blue W8?

- **Yes** means R(W7, W8) = 21. One colouring is the whole proof.
- **No** means R(W7, W8) = 20. That needs an exhaustive, checkable proof.

The lower bound comes from a 19-point colouring published in December 2026
([Zenodo 25663227](https://zenodo.org/records/25663227)). `witness19.txt` is a 19-point colouring found
by this code; it matches that bound and does not improve it. The upper bound is from
Radziszowski's survey [Small Ramsey Numbers](https://doi.org/10.37236/21), as quoted in that record.

## How the search works

There are 2^190 colourings, so trying them all is hopeless. Four ideas cut that down.

1. **Assume a symmetry.** Suppose the colouring looks the same after a shuffle of prime order p
   that moves points in cycles of length p and leaves some points fixed. All lines in one orbit
   then share a colour. With p = 2 and 4 fixed points, 190 choices become about 100.
2. **Add rules only when they are broken.** There are hundreds of millions of possible wheels.
   The solver proposes a colouring, `find.cpp` finds the wheels in it, and each one becomes a new rule.
   This repeats until a colouring survives or the rules contradict each other.
3. **Start with the strongest rules.** Wheels whose lines fall into few orbits give short rules,
   which rule out the most. `preload` finds many of them before the search starts.
4. **Skip mirror-image cases.** Cycles can be reordered and rotated without changing the problem,
   so only one version of each case is tried.

What is left is split into independent pieces that run in parallel.
In profiling on hard cases, about 99% of the time was inside the SAT solver (CaDiCaL, in C++).
Rewriting the Python part in a faster language would therefore save almost nothing.

## Run it yourself

    pip install -r requirements.txt
    python check.py witness19.txt        # check the known 19-point colouring
    python hunt.py 2 4                   # symmetry order 2, 4 fixed points, all cores

On Linux you can also build the faster wheel finder:

    g++ -O3 -march=native -shared -fPIC find.cpp -o find.so

**Resuming:** each finished piece is saved immediately. After Ctrl+C, a crash or a timeout, run the
same command again. At most the piece in progress on each core is lost.

If a colouring turns up, it is written to `FOUND_n20.txt`. Check it with `python check.py FOUND_n20.txt`.

## Run it on GitHub Actions

Actions > hunt > Run workflow. The pieces are shared over 20 jobs with 4 cores each.
At the end of a round the progress is merged and committed to `results/`, and the next round
continues from there. `rounds` caps how many rounds one click can start, at most 5.

The workflow only runs this repository's own code, only when started by hand, and stops by itself.

## Results

For 20 points, by the order p of the assumed symmetry:

| p | fixed points | result |
|---|---|---|
| 11, 13, 17, 19 | all possible | no colouring |
| 7 | 6 | no colouring |
| 7 | 13 | no colouring in an earlier version of the code; not yet repeated with this one |
| 5 | 0, 5, 10 | no colouring |
| 5 | 15 | covered by the gluing result |
| 3 | 2, 5, 8, 11 | no colouring |
| 3 | 14, 17 | covered by the gluing result |
| 2 | 4 | no colouring |
| 2 | 0, 2, 6 to 18 (even) | covered by the gluing result |


Files in `results/` record progress: block types, one fixed line, then extra decisions.
An empty last field means the whole case is finished.

### What these results do and do not mean

- "No colouring" means the SAT solver reported a contradiction. For these symmetric
  searches no proof certificates were made. The gluing result has them ([`gluing/`](gluing/README.md)).
- The p = 3, 2 fixed points case was confirmed with different symmetry breaking and three other
  solvers (`verify.py`). The others have not had that check.
- The p = 7 to 19 rows and the p = 5 rows come from an earlier, simpler version of the search.
- Most colourings have no symmetry at all. Finishing this whole table would **not** prove
  R(W7, W8) = 20. Finding one colouring would prove R(W7, W8) = 21.

## Files

| File | What it does |
|---|---|
| `hunt.py` | the search |
| `find.cpp`, `w.h` | fast wheel finder, optional |
| `check.py` | independent brute-force checker, shares no code with the search |
| `verify.py` | cross-check with other solvers |
| `merge.py` | joins progress files into `results/` |
| `LOG.md` | what was tried and when, including failures |
| `CLAUDE.md` | working notes for continuing with Claude Code |

## A second problem

[`k28-k25/`](k28-k25/NOTES.md) holds a second result: a computer proof that R(K_{2,8}, K_{2,5}) = 22 (the survey lists 22 to 23). Every case has a proof accepted by a
formally verified checker. It is also waiting for outside review.
The desktop app that searched for a 22-point colouring first is in [`k28-k25/hunt22-app/`](k28-k25/hunt22-app/README.md).

## Papers

Drafts, not peer reviewed. Each says who did what and what has not been checked.

- [`paper/wheels.pdf`](paper/wheels.pdf): a computer proof that R(W7, W8) = 20
- [`paper/k28-k25.pdf`](paper/k28-k25.pdf): a computer proof that R(K_{2,8}, K_{2,5}) = 22

## Credits

Built by [codewithpom](https://github.com/codewithpom) with Claude, Anthropic's AI model, which wrote the code
and ran the first experiments. Uses [PySAT](https://pysathq.github.io/) and [CaDiCaL](https://github.com/arminbiere/cadical).
Found a mistake? Please open an issue.
