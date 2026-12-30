# Certificates for "no valid colouring of 22 points"
Valid: every pair has at most 7 common red and at most 4 common blue neighbours. `produce.py` and `formula.py` (not trusted) write a formula and an LRAT
proof (CaDiCaL). `verify.py` (standard library only, no shared code) builds the same formula itself, demands that both are identical clause by clause, and gives
its own copy to `cake_lpr`, a formally verified proof checker. Proofs are deleted after checking; hashes, sizes and the split tree are kept.

    python verify.py lists graphs.txt patterns.txt                       list of cases complete? (1 minute)
    python verify.py shard graphs.txt patterns.txt CAKE_LPR 0 1 OUT CADICAL KEEPDIR JOBS SECONDS MINUTES [ITEM ...]
    python verify.py total graphs.txt patterns.txt OUT...                everything covered?
    python test.py graphs.txt patterns.txt CAKE_LPR CADICAL NEAR_MISS    must every spoiled certificate be rejected?
Items: `main:K` (line K of graphs.txt, counted from 0), `first`, `second:ones,negatives,twos`. If a run leaves items open, run those again and give `total` the old and new records.

## Why a valid colouring satisfies one of the formulas
The offset of a point is x = (red lines) - 12, so it has 9 - x blue lines.

**Assumed, not certified here:** offsets lie in -2..1, at most 7 are 1, at most 10 are negative, at most one is -2, some offset is 0 (the 52 patterns of
`../NOTES.md`, copied to patterns.txt; `verify.py` only checks that they obey these limits).

1. **The case list.** Take a point with offset 0 and call it 21. Name its blue neighbours 0..8 and its red ones 9..20. Let A be the blue graph on 0..8 and d_u the degree
   of u in A. Points u and 21 have d_u common blue neighbours, so d_u <= 4. Two points of A have 21 as a common blue neighbour, so at most 3 inside A.
   Points u and 21 have 4 + d_u + x_u common red neighbours, so s_u = 3 - d_u - x_u >= 0, and d_u <= 4 says s_u >= -1 - x_u. By Fact 1 of the notes the s_u add
   up to at most 3. `verify.py` makes all such graphs by adding points one at a time (the first two conditions survive removing a point) and compares
   them, up to naming, with graphs.txt. For each graph it lists all offset vectors.
2. **Names of 0..8.** A symmetry of A renames the blue neighbours and keeps A, so the offset vector may be taken as the smallest in its orbit.
3. **Names of 9..20.** These may then be renamed freely; it changes nothing on 0..8. Write the colours of the lines from u to 8,7,...,0 as a word (blue = 1) and name the
   points so that the words never increase. All other clauses treat 9..20 alike, so they still hold.
4. **Clauses, in this order.** Variables: lines (i,j) with j >= 9 row by row, true = blue; then for each point 0..20: offset is 1, is negative, is -2.
   - offset flags are consistent; blue lines + [not negative] + [not -2] + [is 1] = 11 (this is "9 - x blue lines"),
   - the offsets of 0..8 are one of the vectors of this group (every first departure from the list is forbidden),
   - at most 7 ones, 10 negatives, one -2; for each pair the blue limit, then the red limit; the ordering of 9..20.
5. **New variables.** Each has a fixed meaning: "p and q", "at least j of the first i literals", "the words agree so far". Give each its meaning and every clause that
   mentions it is true if the count, limit or ordering it encodes is true. `Rules.value` does exactly this for a given colouring; test.py uses it on the near-miss colouring and,
   for the counting clauses, on every assignment of up to 6 literals. "Exactly" is an upper limit on the literals and one on their negations.
6. **Splitting.** When the solver runs out of time, the vectors of a group are halved; a single vector is split on a variable. `verify.py` always visits both sides and `total` rebuilds the tree.

## The last step
The case (graph, offsets) with (minus ones, ones) = (1,0) called P, and the one with (3,2) called Q, are left out of `main` and handled in this order; `total` enforces it.
1. When every `main` item is proved, every point with offset 0, not only point 21, sees P or Q. In both, d_u = 3 - x_u for every blue neighbour u and none has offset -2. The formula `first` takes P around
   point 21 and adds this for every point of offset 0 (clauses that switch off when the offset is not 0; "at least 3 - x common blue neighbours" is enough).
2. When `first` is proved too, every point with offset 0 sees Q. The formulas `second:...` take Q around point 21, add this rule for all points, and fix the number of ones, negatives and twos: one formula for each of the
   26 patterns with at least 2 ones and 3 minus ones. The other 26 cannot contain Q. This replaces the counting argument of `lastcount.py`, which is not needed.

## Not covered
- The assumption above (Facts 1 to 3 and the steps 703481451 -> 15755 -> 359 -> 52, checked with OR-Tools and an own program, no certificates).
- The argument on this page, the Python code of `verify.py`, the compiler and hardware. cake_lpr is verified down to machine code.
