"""Independent brute-force check of a colouring. Shares no code with the search.
usage: python check.py FILE      (0 = red, 1 = blue)"""
import sys
from itertools import combinations, permutations

def find_wheel(rows):
    n = len(rows)
    for c, L in (('0', 6), ('1', 7)):                       # red W7, blue W8
        for h in range(n):
            N = [x for x in range(n) if x != h and rows[h][x] == c]
            for S in combinations(N, L):
                for p in permutations(S[1:]):
                    if p[0] < p[-1]:
                        q = (S[0],) + p
                        if all(rows[q[i]][q[(i+1) % L]] == c for i in range(L)): return c, h, q

rows = [l.strip() for l in open(sys.argv[1]) if l.strip() and set(l.strip()) <= set('01-')]
n = len(rows)
if not n or any(len(r) != n for r in rows): sys.exit('not a square matrix')
if any(rows[i][i] != '-' or rows[i][j] != rows[j][i] or (i != j and rows[i][j] == '-') for i in range(n) for j in range(n)):
    sys.exit('not a complete, symmetric colouring')
w = find_wheel(rows)
if w: sys.exit(f'INVALID: colour {w[0]} wheel with hub {w[1]}, rim {w[2]}')
print(f'VALID: {n} vertices, no red W7 and no blue W8, so R(W7, W8) >= {n+1}')
