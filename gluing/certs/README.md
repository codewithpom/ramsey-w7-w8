# Certificates for the gluing step
`produce.py` (not trusted) writes for each pair a `.cert` file and an LRAT proof from CaDiCaL. `verify.py` (standard library only) rebuilds every
clause from its wheel or twin pair and hands that formula and the proof to `cake_lpr`, a formally verified proof checker.
Points: 0 is the chosen point, 1..r its red neighbours, r+1..19 its blue ones. Unknown line (x,y) has number (x-1)b + y-r; true = blue.

    order R|B x y : clauses      x, y (counted from 0 on that side) are twins; row x <= row y
    wheel r|b hub ring... : clause

`python test.py LISTS CAKE_LPR CADICAL` feeds the checker spoiled certificates. The workflow `certs.yml` checks all pairs, keeps hashes and sizes
for each, and about 100 whole certificates.
Not covered: that `lists/` is complete, the counting argument in `../README.md`, and the soundness of ordering twins (rows and columns
together, all in the same direction: the smallest colouring read row by row satisfies them all).
