# Gluing: an attempt that covers colourings with no symmetry
**Status: complete, not yet reviewed by anyone outside this project.** Every one of the 205812 pairs is impossible, so R(W7, W8) <= 20.
With the 19-point colouring in `../witness19.txt` this gives R(W7, W8) = 20.

| Check | Solver | Pairs impossible | Timeouts | GitHub run |
|---|---|---|---|---|
| `glue.py`, `run.py` | CaDiCaL 1.5.3 | 205812 of 205812 | 0 | 52570644823 |
| `second.py` | Glucose 4 | 205812 of 205812 | 0 | 52575128435 |

Both read the same `lists/`, which were recounted by separate code. 
**Proof certificates (30 December 2026).** For every one of the 205812 pairs, CaDiCaL wrote an LRAT proof and the formally verified checker `cake_lpr` accepted it.
`certs/verify.py`, which shares no code with the gluing programs, rebuilt every clause from its wheel or twin pair first (GitHub run 52659755297, 54 GB of proofs).
The proofs were checked and deleted; `certs/records/` keeps the size and SHA-256 of each, and `certs/produce.py` makes any of them again.
So the solvers need not be trusted. The certificates do not cover the counting argument, the ordering argument or the completeness of `lists/`.

Suppose 20 points are coloured with no red W7 and no blue W8. At a point v let r and b = 19 - r be its red and blue degrees,
and t(v) = red lines among its red neighbours + blue lines among its blue neighbours (one-colour triangles at v).

1. The number of one-colour triangles is T = C(20,3) - (1/2) sum r*b, and sum t(v) = 3T. So the average of t(v) - (171 - 1.5 r b) is 0,
   and **some point has t(v) >= 171 - 1.5 r b**.
2. Its red neighbours contain no red 6-ring and no blue W8; its blue neighbours contain no blue 7-ring and no red W7.
   Most lines without a 6-ring: 11, 13, 16, 20, 21, 23, 26 on 6..12 points. Without a 7-ring: 15, 16, 18, 21, 25, 30, 36, 42, 49 on 6..14 points
   (`dense.cpp`; beyond that ex(n) <= floor(n ex(n-1)/(n-2))). So that point has r = 7, 8, 9, 10 or 11.
3. All possible neighbourhood graphs are in `lists/` (`dense.cpp` then `filt.py`). The numbers of pairs with enough lines are
   345, 24921, 133177, 47010, 359: total 205812 (`pairs.py`).
4. For each pair only the r*b lines between the two sides are unknown. `glue.py` asks a SAT solver; it adds broken wheels as it meets them,
   and orders interchangeable points. Only an explicit False counts as impossible.

Checks: `control.py` rebuilds the 19-point colouring from each of its 19 points. Every list used here was recounted by separate code and the counts agree:
`chk.py`/`chk2.cpp` from geng for red 7-10 and blue 8-10; `ext2.py` (starting from geng's 10-point graphs) for red 11 and blue 11, 12.
`audit.py` tests the counting step on random colourings and looks up the 19-point colouring's neighbourhoods in the lists.
Still to do: have it reviewed by someone outside this project.
