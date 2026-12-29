# Context for Claude Code

Goal: decide whether R(W7, W8) is 20 or 21. Read README.md for the method and LOG.md for the history.

## Rules
- Never call the problem solved unless `check.py` accepts a 20-point colouring (then the answer is 21), or there is
  an exhaustive proof covering colourings with NO symmetry (then it is 20). Ruling out symmetric cases is not enough.
- Only `status is False` from the solver counts as "impossible". Timeouts and errors never do.
- After changing symmetry breaking or splitting: check that `hunt.py 3 1 --n 19` still finds a colouring, that
  `check.py` accepts it, and that `hunt.py 3 2` still finishes with nothing found.
- `split_vars` must stay deterministic, or saved pieces in results/ no longer line up. If PRELOAD, the seed or the
  weighting changes, old whole cases stay valid, but loose pieces may no longer be reused.
- Before claiming anything new, search arXiv and Zenodo. Others are active on small Ramsey numbers.
- Add every experiment to LOG.md, including failures, and keep the README results table in step with results/.
- GitHub Actions: start runs by hand, one at a time, and keep the round limit.

## Next steps
1. When a run ends: `git pull`, then `python merge.py 20 P FIXED` prints progress. Update LOG.md and README.md.
2. Order 2 with 6, 8, 10, ... and 2 and 0 fixed points. Then order 3 with 14 and 17, and order 5 with 15.
3. Repeat the order 7 case with 13 fixed points using the current code.
4. Save proof certificates (DRAT) for finished cases.
5. The real gap is colourings with no symmetry. Ideas: glue together neighbourhoods of a point, or a better
   heuristic search. Test any heuristic at 19 points first.
