"""Independent check of a colouring file. Shares no code with the search engine.

    python checker.py FOUND_22.txt

The file holds one line per point: '0' = red, '1' = blue, '-' = the point itself.
Lines starting with '#' are comments. Rules checked, straight from the definition:
no two points have 8 common red neighbours, no two have 5 common blue neighbours.
"""
import sys
from itertools import combinations


def read_matrix(path):
    with open(path, encoding="utf-8") as f:
        return [s.strip() for s in f if s.strip() and not s.startswith("#")]


def check(rows, n, red_limit=8, blue_limit=5):
    """Return (True, message) or (False, reason)."""
    if len(rows) != n or any(len(r) != n for r in rows):
        return False, "the table is not %d by %d" % (n, n)
    for i in range(n):
        for j in range(n):
            if (rows[i][j] not in "01") != (i == j) or (i == j and rows[i][j] != "-"):
                return False, "bad character at row %d, column %d" % (i, j)
            if rows[i][j] != rows[j][i]:
                return False, "the table is not symmetric at %d, %d" % (i, j)
    for digit, name, limit in (("0", "red", red_limit), ("1", "blue", blue_limit)):
        friends = [frozenset(j for j in range(n) if rows[i][j] == digit) for i in range(n)]
        for a, b in combinations(range(n), 2):
            common = friends[a] & friends[b]
            if len(common) >= limit:
                return False, "points %d and %d have %d common %s neighbours" % (a, b, len(common), name)
    return True, "VALID: %d points, every pair checked in both colours" % n


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    table = read_matrix(sys.argv[1])
    ok, text = check(table, len(table))
    print(text if ok else "NOT VALID: " + text)
    sys.exit(0 if ok else 1)
