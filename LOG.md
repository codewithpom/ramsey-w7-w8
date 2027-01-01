# Research log

Newest entry last. Failed attempts and bugs are included on purpose.

## 29 December 2026

**Target chosen.** R(W7, W8) had just been narrowed to 20 or 21, and 20 points is small enough for a SAT solver.

**First search.** Assumed a symmetry of prime order and added wheel rules only when broken.
- 19 points, order 3, 1 fixed point: found a valid colouring in about 5 seconds. Matches the known bound.
- 20 points: no colouring with symmetry of order 11, 13, 17 or 19, none with order 7, and none with
  order 5 and 0, 5 or 10 fixed points. Order 3 and order 2 timed out.
- Plain simulated annealing found nothing at 20 points. It also failed at 19, where a colouring exists,
  so that says nothing.

**Skipping mirror-image cases.** The order 3, 2 fixed points case went from a 7-minute timeout to seconds.
That looked too good, so it was repeated with different symmetry breaking and three more solvers. All agreed.
Order 3 with 5, 8 and 11 fixed points was then ruled out as well.

**Stronger starting rules.** Feeding short rules to the solver first cut a benchmark from 134 s to 88 s.
Profiling hard cases showed about 99% of the time inside the SAT solver.

**Bug: interrupted solves.** The first GitHub Actions test failed because the stop signal hit the solvers
mid-solve. The code relied on the solver raising an error in that situation. It now accepts only an
explicit "impossible" answer. No wrong result was seen, but progress from that test was thrown away.

**Started:** order 2, 4 fixed points, on GitHub Actions
([run](https://github.com/codewithpom/ramsey-w7-w8/actions/runs/52536312230)). Result pending.

**Result: order 2, 4 fixed points is ruled out.** All 6,918 cases came back impossible after 1 h 14 min on 20 jobs.
No proof certificates were saved, and this case has not been repeated with a second solver.

**Started:** order 2, 6 fixed points, on GitHub Actions. Result pending.

## 29 December 2026: gluing neighbourhoods (no symmetry assumed)
- Counting one-colour triangles shows some point has a crowded neighbourhood with 7 to 11 red lines. That leaves 205812 pairs of neighbourhoods. See gluing/README.md.
- First version: 25 random pairs, 24 impossible, 1 timeout, slowest finished 145 s. With interchangeable points ordered: all 25 impossible, slowest 0.4 s.
- Red 7 (345 pairs) and red 11 (359 pairs): all impossible. The other 205108 pairs are queued on GitHub. **Not a proof until they finish and are checked.**
- All ten neighbourhood lists recounted by separate code (geng, chk2.cpp, ext2.py): same counts.
- **First full gluing run: 205812 of 205812 pairs impossible**, no timeouts, slowest 188 s (run 52570644823, 22 minutes, results in gluing/results/). Points to R(W7,W8) = 20.
- Wrote second.py from scratch (Glucose 4, own wheel finder, other ordering). It rebuilds the 19-point colouring from all 19 points; first 258 pairs impossible. Full run started. No claim of "solved" before it agrees.
- Cancelled the order 2, 6 fixed points search: the gluing covers it. Finished cases were saved.
- R(K_{2,8}, K_{2,5}) on 22 points: **no colouring has exactly 12 red lines at every point** (run 52561099318, 20/20 shards). 7319447 simple connected cubic graphs (the known total) and the connected multigraphs were tested; 33 graphs passed the square test and none gives a colouring; 234 disconnected ones, none. Other degree patterns stay open.
- **Second full check agrees: 205812 of 205812 pairs impossible** with Glucose 4 and separately written code (run 52575128435, no timeouts, slowest 136 s). Computer proof that R(W7,W8) = 20. Still needed: outside review, saved proof files, one more literature search before announcing.

## 30 December 2026
- Wheels: proof certificate pipeline added (gluing/certs, workflow certs.yml). 920 random pairs verified with cake_lpr; full run started.
- 22 points: 359 offset patterns cut to 52, and the rest reduced to 13316 neighbourhood graphs (k28-k25/NOTES.md). Sweep prepared, not yet run.
- Wheels: a separate referee pass (AI, same project) found no error; it regenerated all ten lists, wrote a third gluing check for samples and tested the pipeline on smaller cases with known answers. 22 points: pattern steps rechecked with exact integers, same 359 and 52.
- **Proof certificates: all 205812 pairs verified** by cake_lpr after an independent rebuild of every clause (run 52659755297, 32 minutes, 54 GB of proofs checked and deleted, hashes in gluing/certs/records/).
- 22 points: full sweep of the 13316 neighbourhoods started (run 52664434117). It will probably need more than one run.
- 22 points: second, separately written checker added; much faster, so the full run switches to it (workflow second22). The slower sweep was stopped and its partial results kept.
- **22 points: first full pass complete, nothing found.** 13275 of 13277 neighbourhoods by run 52670683527, the last two by last22.py. Points to R(K_{2,8},K_{2,5}) = 22. Needs proof certificates, a second check of every step and a literature search before any claim.
- 22 points: proof certificate pipeline added (k28-k25/certs, workflow certs22.yml), full run started. An independent recount by the referee helper gives the same 359 and 52 patterns.
- 22 points: referee helper found no error; its own encoding settles 2116 random cases and the last step.
- **22 points: all proof certificates verified** (run 52698018974, 13304 items, 786925 offset cases, items 13304 proofs 13347 proof bytes 118932876749 hours 31.4 tools [('7a44990495030627388362d378bba1fd138454e46d84e2a31e8b4ce82686da16', 'bafcc4d6fa18d993ec137bdfd519b8f04ede005c848d02077ad40dd9c304165e')]). Computer proof that R(K_{2,8},K_{2,5}) = 22, waiting for outside review.
- Added the Hunt 22 desktop app (k28-k25/hunt22-app) that searched for more than 10 hours and stopped at one broken pair.

## 1 January 2027
- Added the draft wheel paper (paper/). The keeper of the Small Ramsey Numbers survey, asked by email, was not aware of an earlier proof. He did not review ours.
- Added the draft paper on R(K_{2,8},K_{2,5}) = 22 and a valid 21-point colouring (k28-k25/witness21.txt), so the lower bound can be checked here too.
