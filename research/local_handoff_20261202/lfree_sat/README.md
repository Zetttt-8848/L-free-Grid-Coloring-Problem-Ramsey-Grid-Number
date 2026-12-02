# L-free SAT strategy laboratory

This project investigates how to exploit the structure of the L-free grid to improve search. What is achieved in the first stage is maturity
Encoding, candidate generation, and conflict-driven strategy layers on top of the CDCL solver; C++ without modifying the solver
Conflict analysis kernel, also does not call existing MaxSAT or local search methods original algorithms.

The target directions are strictly (r,c), (r+d,c), (r+d,c+d), d>0. See property.md.
Complete colorings found by the program must be independently checked with verifier.py; candidates with violations are not constructs.

## Implemented

| Documentation | Features |
|---|---|
| solver.py | One-hot encoding of the paper, equivalently decodable weak encoding, color first appearance symmetry elimination, variable order and phase hints |
| repair.py | Reuse conflict learning, select and unfreeze grids based on random, boundary structure, and actual color blocking |
| hs_repair.py | Accumulate unsatisfiable cores, find the minimum hit set, and allow refreezing of grids that do not need to be modified |
| local_search.py ​​| Incremental color change cost, noise escape, dynamic conflict weight, save the complete best candidate |
| verifier.py | A standalone checker that relies only on the standard library |
| benchmark.py | Cold start encoding ablation; same total wall clock budget |
| extension_benchmark.py | Extensions of the same smaller construct: phase, random, blocked, hs comparison |
| local_benchmark.py | Weighted/unweighted comparison with the same initial value and number of steps |
| candidate_benchmark.py | Phase/conflict repair comparison of the same complete near solution |
| guided_search.py ​​| Candidate search alternates with SAT repair, and failed cores are fed back to the next round of candidates |
| core_feedback.py / core_feedback_fast.py | Core taboos with specific colors; reference implementation and cache scoring implementation |
| feedback_benchmark.py | Pure local search, no feedback repair, same-budget ablation with feedback repair |
| feedback_evidence_audit.py | Check candidates independently and re-verify each core with another SAT backend |

## Environment and Verification

Tested with Python 3.13.5, python-sat 1.9.dev15. Cold start experiments using Glucose 4.1
(`g4`), repair experiments were performed using CaDiCaL 1.9.5 (`cadical195`); hitting-set sub-question uses
PySAT Hitman/RC2 and Glucose3. Backend versions cannot be mixed into a speedup ratio.

Execute in this folder:

```text
python -X utf8 -m unittest discover -s tests -v
python -X utf8 local_search.py --self-test
python -X utf8 verifier.py inputs/paper20.json
```

Example with total time limit (8 seconds upper limit for each subtask):

```text
python -X utf8 extension_benchmark.py --sizes 20 --methods phase,random,blocked,hs --seconds 8 --run-id my-extension
```

Explore close solutions to 21×21:

```text
python -X utf8 local_benchmark.py --seeds 10,11,12,13 --steps 500000 --seconds 20 --run-id my-local
```

Result directories are prohibited from being reused to prevent historical records from being overwritten. The conflict budget in the CLI is the backend software
Budget; use benchmark wrapper when total time limit is required. Partial repair algorithm in single round budget
An early return occurs when exhausted, and this return does not count as "solve faster".

## Research and Judgment

The order of evaluation is: correctness → ablation of the same input and same budget → verification of new permutations or new sources → larger
Example. Metrics observed include the proportion of legal constructs found, total time, cumulative conflicts, and repair trajectories.
The number of remaining violations in the near solution is an auxiliary indicator and cannot be converted into the percentage left to complete the proof.

The witness source of the paper is arXiv:2502.05162v1 Figure 3. Earlier literature has used direct color change
Local search. The potential contribution of the current work needs to fall on reproducible strategy design and experimental improvement,
Cannot fall on "First time SAT/local search".

See reports/phase1.md to view the actual measurement results and next steps.

## Core feedback closed loop

Let SAT discover frozen assignments under the full mesh constraint F`v1=a1,...,vt=at`Cannot be completed.
What the candidate generator remembers is "these specific assignments cannot be true at the same time", not the prohibition of these grids themselves.
Each color change simultaneously evaluates the geometry L violation cost and the learned core cost; it also directly extracts the current violation from
Change the color of the selected grid in the core. New candidates enter the same SAT instance again, retaining previous conflict learning.

First unfreeze the grid covering all current violating L's to prevent SAT from repeatedly reporting only the single L in front of it.
Then continue thawing based on the real failed core; no core will be generated when the budget is exhausted. The core only does soft heuristics,
Candidate spaces are not deleted as additional assumptions. A maximum of 512 cores can participate in candidate scoring. Repeated cores can
Power-up; all extracted cores remain for review. The core here is not guaranteed to be minimal.

The following example will run 3 strategies in series, 4 pairs of the same initial values, with a budget of 8 seconds for each job.
Also set a 2 second process closing margin. The output directory cannot already exist.

```text
python -X utf8 feedback_benchmark.py --run-id my-feedback --family extension --seeds 20,21,22,23 --seconds 8 --epoch-steps 2000
```

See reports/phase2.md for closed-loop design, independent verification, and measured limitations.

Current results: 85 tests passed, 46,889 deduplication cores independently coded and another SAT backend
Review; closing the loop has actually changed the candidate decision. But the final control has not yet shown the speedup, 17×17 small sample
The upper feedback group also regressed and no legal structure of 21×21 was found. Therefore the feedback mode remains experimental,
Pure local search and no feedback control are both retained.
