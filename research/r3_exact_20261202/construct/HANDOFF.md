# Restart: full side-21 construction and seed-relative repair

**Certified interval: 21 <= R3(L) <= 138.** The following exhaustive tests constrain repairs near specified matrices only. All coordinates are zero-based (x,y), and arrays have x as their outer index.

## What is established

1. **FINITE-CHECKED.** Every proper three-coloring of S21 differs from the archived local71 matrix in **at least 31 cells**. In the exhaustive first-difference partition, all six radius-30 shards fail. The previous full-square projected-color argument gave at least 18. No attaining proper repair is known. See `proper_results.json`, `proper_extension.json`, `shards20.json`, and `shards30.json`. This result is local to the literal input and its symmetry images.
2. **FINITE-CHECKED.** At radius <=20 from local71, any square with exactly one defective L has its defect at the original three cells (14,6), (17,6), (17,9). No proper board occurs at that radius either. The independent two-conflict solver closed radius 20 in 2,046,975 nodes. Its radius-21 single-defect search reached the 4,000,001-node cutoff. See `initial.json`, `deep.json`, `independent.json`, and `independent_deep.json`. Same-site one-defect boards are outside this target.
3. Four unrestricted 800,000-move constructive attempts started at translated or perturbed seeds and at a separate rectangle plus a random row. Initial defect counts 24,26,18,149 fell to 4,5,5,3, respectively, with best grids at Hamming distances 300,279,293,26 from local71. Exact follow-up on the first three best grids proved each radius-16 ball contains neither a proper square nor *any* single-defect square (188,103 / 49,151 / 51,851 nodes). The entire initial and best boards, literal physical defects, fixed-stride hashes and palette/antidiagonal canonical fingerprints are in `free_results.json`; see `rescue16.json`. Capped random trajectories supply no exclusions beyond these exhaustive repair tests.
4. The exact value of R3(L), unrestricted S21 construction, and a repair attaining the respective lower bounds on distance remain UNDECIDED. The base is `5226efedc4ef78a7c383b042611d7987a669dd90`.

## Coverage and proof

For proper repairs, a node fixes assigned colors, records unspent Hamming budget, and temporarily forbids changes to certain earlier cell alternatives. Each currently monochromatic L must have an editable vertex whose color differs in the final board. Choose one such L. Partition targets by its **first edited** eligible vertex in the enumerated order, then by that vertex's replacement color. Only that vertex costs one edit. All earlier candidates stay fixed at their original values for that child. Roll back all local locks when returning to the parent. For any collection of currently violated Ls with pairwise disjoint sets of editable vertices, each needs a different edit. Empty editable sets prune the node. This describes `proper.cpp`: its heuristics choose edges and greedy packings, while the two sound deductions and exhaustive branching justify every exclusion. A proper target satisfying all node commitments always remains on some child path until a leaf. At depth zero the current board is checked. All trees are finite since the remaining budget decreases at each recursive call.

At the root, local71's unique violated L must change. Number its vertices in pattern order. In shard j=0,...,5, the first edited vertex is floor(j/2); lock earlier vertices unchanged. Replace that vertex's original color v by (v+1+(j mod 2)) mod 3. Charge one edit. The six families are disjoint and cover every proper square. All six radius-30 trees are fully exhausted and the per-shard budget exceeds their actual sizes. Calibration at radius 20 matches the unsharded count, root included.

The one-defect solver must remove the original violated edge when the initial state has precisely one bad edge. For multiple-defect starts it permits every possible surviving defect. Select the starting edge whenever it remains violated and its elimination is mandatory. Otherwise if at least two violations remain, at least one of any two must be fixed. Branch on their combined eligible vertices, partitioning by first hit as above. Of a packing of pairwise-disjoint editable sets, at most one edge may survive; it takes at least packing size minus one additional edits. Stop positively only when at most one bad edge remains, distinct from the forbidden original if present. `verify_mobility.cpp` implements this proof independently of the first Python discovery search, which instead reserves a potential surviving edge. The two solvers independently agreed through radius 7. Repository witnesses and saved best boards are independently scored by enumerating literal directed Ls directly from each horizontal pair. `run_independent.py` cross-checks 15 small one-defect cases against brute-force Hamming enumeration. `run_proper.py` tests the minimum proper repair distance of the all-zero 2- and 3-squares by exhaustive three-color enumeration. `proper.cpp` and `verify_mobility.cpp` were independently code-reviewed in-session; this package includes replayable exhaustive programs, with no Lean formalization or external peer review.

## Replay

From this directory, with Python 3.12 and g++ 14 (C++17), use one process at a time. Shell limits are optional reproducibility guards.

```sh
g++ -O3 -std=c++17 verify_mobility.cpp -o /tmp/r3-mobility
g++ -O3 -std=c++17 proper.cpp -o /tmp/r3-proper
g++ -O3 -std=c++17 free_search.cpp -o /tmp/r3-free
python -B mobility.py > /tmp/r3-initial.json
python -B mobility.py --minimum 5 --maximum 8 --node-cap 500000 --seconds 40 > /tmp/r3-deep.json
python -B run_independent.py /tmp/r3-mobility 7,8,9,10,11,12 4000000 /tmp/r3-ind.json
python -B run_independent.py /tmp/r3-mobility 13,14,15,16,17,18,19,20,21 4000000 /tmp/r3-ind-deep.json
python -B run_proper.py /tmp/r3-proper 20,21,22,23,24,25,26 8000000 /tmp/r3-proper1.json
python -B run_proper.py /tmp/r3-proper 27,28,29,30 8000000 /tmp/r3-proper2.json
python -B shards.py /tmp/r3-proper 20 8000000 /tmp/r3-shards20.json
python -B shards.py /tmp/r3-proper 30 8000000 /tmp/r3-shards30.json
python -B free_runs.py /tmp/r3-free --output /tmp/r3-free.json
python -B rescue.py /tmp/r3-mobility 16 500000 /tmp/r3-rescue.json
sha256sum -c SHA256SUMS
```

The shard runner skips completed entries. To replay from scratch use a new output filename. C++17 search integer inputs and board scores are exact. The seed's SHA-256 is stored in the JSON outputs. The phase based on random numbers records seeds and complete matrices. Its recomputed physical defects are independently meaningful even if another standard library uses a different pseudorandom trajectory.

## Next precise question

Does the diversified 4-defect translated-x board admit a proper square, or a one-defect square, after releasing a radius larger than 16? Does any proper square agree with local71 at 410 or more of its 441 coordinates (distance <=31)? These have different consequences. The latter extends a seed-specific obstruction. Direct constructive work should prioritize a new physical basin or a non-Hamming neighborhood around one of the three distant grids. Initial commands for bounded next levels, with untouched output paths, are

```sh
timeout 60 python -B rescue.py /tmp/r3-mobility 18 1500000 /tmp/r3-rescue18.json
timeout 60 python -B shards.py /tmp/r3-proper 31 8000000 /tmp/r3-shards31.json
```

The first command stops on a verified proper board. A cutoff in either command leaves the corresponding branch open. The root card records chronological budgets and evidence scopes, including the transition from exhaustive exclusions to free search and back to exact testing of new constructive seeds.

## Subsequent radius-18 checkpoint

The rescue18.json run completed on all three diversified candidates. The no-proper/no-single-defect result now covers radius 18 (889,961, 182,149 and 197,567 nodes respectively). The previous radius-18 restart has therefore been executed. See RESCUE18_CARD.md. A new search should prioritize construction outside these balls; the remaining close-to-seed option is the radius-31 shard command above.
