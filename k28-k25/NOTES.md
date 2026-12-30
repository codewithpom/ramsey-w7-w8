# Proof notes: is R(K_{2,8}, K_{2,5}) equal to 22 or 23?

Status (30 December 2026): **computer proof that R(K_{2,8}, K_{2,5}) = 22, waiting for outside review.** No valid colouring of 22 points exists.
Two full passes agree: Glucose 4.2 (`second22.py`, `last22.py`), and CaDiCaL with an LRAT proof for every case, each accepted by the formally verified checker cake_lpr
(`certs/`, run 52698018974). The reduction to 52 offset patterns and the written argument are not covered by the certificates; they were rechecked with separate code.
The argument and code were written by Claude (an AI), and nobody outside this project has checked them. The sections below are in the order the work was done.

## Setup

Colour the lines between 22 points red or blue. Call it valid if

- every pair of points has at most 7 common red neighbours, and
- every pair of points has at most 4 common blue neighbours.

A valid colouring exists exactly when R(K_{2,8}, K_{2,5}) = 23.

Let point u have r_u = 12 + x_u red lines. Call x_u its offset. For two points u and v, let c_uv be their
number of common red neighbours. Counting the other 20 points gives

    common blue = 20 - r_u - r_v + 2*[uv is red] + c_uv

so "at most 4 common blue" is the same as c_uv <= x_u + x_v + 8 - 2*[uv is red].

## Fact 1: the slack rule

Define the slack of a pair as

    g_uv = 6 + x_u + x_v - c_uv    if uv is red
    g_uv = 7 - c_uv                if uv is blue

**Claim.** For every point u, the sum of g_uv over the other 21 points is exactly 3 + x_u^2.

Proof. The sum of c_uv over v counts red paths of length 2 from u, so it is the sum over red neighbours w
of (r_w - 1), which is the sum of (11 + x_w). The caps add up to the sum over red neighbours of
(6 + x_u + x_w), plus 7(21 - r_u). Subtracting, the x_w terms cancel, leaving

    r_u (x_u - 5) + 7(21 - r_u) = 147 + r_u (x_u - 12) = 147 + (x_u + 12)(x_u - 12) = 3 + x_u^2.

**Claim.** The colouring is valid exactly when

    g_uv >= max(0, x_u + x_v - 1)     for red pairs
    g_uv >= max(0, -1 - x_u - x_v)    for blue pairs.

This follows by comparing each cap with min(7, x_u + x_v + 8 - 2*[uv is red]).

So the right-hand sides at each point can add up to at most 3 + x_u^2. For a point with exactly 12 red lines,
the whole budget is 3. Both claims were also checked by computer on 2,000 random colourings.

## Fact 2: a matrix form

Let A be the red adjacency matrix, X the diagonal matrix of offsets, and M = A - X. Every row of M adds up to 12, and

    M^2 + M = 7J + 2I + L

where L is the Laplacian of the multigraph whose edge weights are the slacks g_uv. Because L has no negative
eigenvalues, every eigenvalue t of M other than the 12 satisfies t^2 + t >= 2, so t >= 1 or t <= -2.
This has not been used yet. It is the most promising unused tool.

## Fact 3: offsets are limited

Let a be the largest offset and -b the smallest.

- The point with offset a has 12 + a red neighbours, and Fact 1 forces their offsets to add up to at most 15 - 11a.
- The point with offset -b has 9 + b blue neighbours, and Fact 1 forces their offsets to add up to at least 8b - 12.

Sort the offsets. The top 9 + b and bottom 12 + a overlap in a + b - 1 places. Combining the two bounds gives

    a^2 + a + b^2 - 5b <= 27

so a <= 5 and b <= 8.

A program (`enum.cpp`) then listed all 703,481,451 multisets of offsets in that range. For each point it tested the
cheapest possible choice of red neighbours against Fact 1. 15,755 multisets passed.

A second program (`ilp3.py`) required the numbers of red lines between groups of equal offset to match from both
sides. **359 multisets passed, all with offsets from -2 to 2.** An earlier run limited to offsets from -3 to 3
also ended with 359.

**So in any valid 22-point colouring, every point has between 10 and 14 red lines.**

This step relies on computer checks, and the second program uses a floating-point integer solver (HiGHS), so a
publishable version should repeat it with exact arithmetic.

## Fact 4: when every point has exactly 12 red lines

Write N for the graph whose edge weights are the slacks. Here every point of N has degree 3, and

    (2A + I)^2 = 28J + 21I - 4N.

- **Finite list.** det(21I - 4N) = 9 det(2A + I)^2 / 625, so it must be a perfect square. N is a loopless cubic
  multigraph on 22 points: 61,133,757 connected ones according to OEIS A000421, plus the disconnected ones.
- **Parity.** The number of red lines among a point's 12 red neighbours is half the sum of (6 - N_uv), and must be whole.
  So the slack on a point's red lines is 0 or 2, and on its blue lines 1 or 3. The red slack forms closed loops.
- **Triangles.** trace(A^3) = 1584 - trace(AN), and trace(A^3) is 6 times the number of red triangles, so the number of
  points on those loops is a multiple of 3.

`gen.cpp`, `filt.cpp` and `disc.cpp` list every N that passes the square test. `build.py` then asks a SAT solver
whether a red graph with exactly those slacks exists. The workflow `regular22` runs all of it. Result: pending.

This covers one of the 359 patterns.

## Fact 5: symmetric cases

A SAT solver found no valid colouring with a symmetry of order p in these cases:

| p | fixed points |
|---|---|
| 11 | 0 |
| 7 | 1, 8 |
| 5 | 2, 7 |
| 3 | 4 |

Undecided: order 3 with 1 fixed point (timed out after about 260 s). Order 2 timed out with 0 and 2 fixed points in
an older encoding. Other cases have not been tried. No proof certificates were saved.

## What is still missing

1. A contradiction, or an example, for the 359 remaining patterns. The simplest is x = 0 everywhere: a graph where
   every point has 12 red lines and total slack 3.
2. Use of the eigenvalue condition in Fact 2.
3. A literature check just before claiming anything.

## Regular case finished (29 December 2026)
Run 52561099318, all 20 shards: no 22-point colouring has exactly 12 red lines at every point. 33 connected and 234 disconnected graphs reached the last step and none gives a colouring. The non-regular degree patterns are still open.

## Fewer patterns, and a neighbourhood method (30 December 2026)
- `prof.py`: for groups of points with equal offset, the number of red 2-paths between groups must equal the sum of caps minus slack.
  This cuts the 359 patterns to 52 (one is the finished regular case). In all 52 the offsets lie in -2..1, at most 7 are 1, at most 10 are negative, at most one is -2,
  and some point has offset 0. Identities checked on 400 random colourings (`proftest.py`). Rechecked with exact integer arithmetic (`exact22.py`, OR-Tools CP-SAT): 15755 -> 359 -> 52, the same patterns.
- Take a point with 12 red lines. The blue graph K on its 9 blue neighbours has a short list: 13316 graphs (`nbs.py`). `nbt.py` asks a SAT solver, for one K,
  whether the rest can be completed, with all offsets unknown. If every K is impossible, no 22-point colouring exists.
- Control: a colouring with one bad pair is accepted from all 20 usable points when that limit is loosened by 1, and rejected at the real limit.
- First 7 random K: all 7 impossible, from 0.2 s to about 140 s each. The other K are untested.
- `cube.py` splits a K by the offsets of its points. Two K that had run out of time at 120 s are then fully impossible in about 4 minutes each. `cover.py` checks the lists against a colouring with one bad pair.
- **Second checker** (`second22.py`, `run22.py`): written separately, Glucose 4.2, sequential counters, no slack rule, own list and offset cases. It is much faster than `nbt.py`: K that had
  parts left after 280 s finish in 5 to 77 s. Its list has 13277 K; the other 39 have no allowed offsets. Controls: from all 20 usable points the one-bad-pair colouring is accepted when loosened and
  rejected otherwise, and with the limit loosened by 1 it finds a full colouring from K and the offsets alone in about a second (6 of 6).

## First full pass complete (30 December 2026)
- Run 52670683527: 13275 of 13277 neighbourhoods impossible in all offset cases (786925 cases, 68 CPU hours); one offset case each was left in the other two (20 minute limit).
- `last22.py`: in any colouring still possible, every point with 12 red lines has one of those two neighbourhoods. With that rule the first is impossible (227 s, Glucose 4.2).
  Then every such point is of the second kind; `lastcount.py` leaves 4 of the 52 patterns, and all four are impossible (at most 256 s; the last with CaDiCaL 1.5.3).
  `last22_test.py` compares the extra rules with a direct check on random colourings.
- **So one full pass finds no 22-point colouring, which points to R(K_{2,8}, K_{2,5}) = 22.** (Written before the second full pass and the certificates.)
- **Referee pass (AI, same project), 30 December 2026: no error found.** Own enumeration, pattern tests and case list agree (15755, 359, 52; 13277 graphs, 786925 cases). Own encoding with CaDiCaL 1.9.5:
  2116 of 2116 random cases impossible, and the whole last step impossible (at most 27 s per part). With the blue limit loosened to 5 the formula accepted 390 of 390 views of real colourings and found 59 of 59 unaided.
