# L-free grid dedicated SAT search: first round of actual test report

Date: 2026-10-12 (user time zone). Research purpose: Use question structure to make search strategic choices
In the next step, we will also strive to construct a 21×21 three-color L-free grid.

**Conclusion: A workable and verifiable strategy prototype has been delivered. Dynamic weighting improves this set of near-solution experiments
Candidate quality, recording method optimization significantly reduces prototype overhead; SAT solution success rate has not been proven to be stable
Raising, no legal 21×21 construction was found. The proven lower bound for Ramsey is still 21. **

## 1. Where does the benchmark come from?

Study Mammel–Smith–Yerger’s [2502.05162v1 Section 3](https://arxiv.org/html/2502.05162v1#S3)，
Extract the complete 20×20 staining of Figure 3 and save it as inputs/paper20.json. independent inspection
For all 2470 L's in the specified direction, the number of violations is zero. Keep the original PDF without changing the original paper or existing research.

This experiment fixes the directions (r,c), (r+d,c), (r+d,c+d), d>0, does not wrap around, and does not prohibit other directions at the same time.
The complete rules and coding fidelity argument can be found in ../property.md. A valid 21×21 structure will be derived
R_3(L)≥22; the remaining one or two violations L cannot raise the lower bound.

The paper has tested fixed initials, borders, diagonals and triangle extensions. earlier
[Paper by Canakci et al.](https://arxiv.org/html/2312.01159v1#S3)Direct color change has been used
Local search. You cannot rename these existing methods and claim originality.

This time, the basic coding is reconstructed according to the paper; the complete executable code of the appendix was not found, so it is not claimed
Exactly reproduce the author's implementation or runtime on the author's hardware. The basic strategy and the new strategy are compared on the local machine.

## 2. Implemented strategies

| Strategy | How to choose a search direction | Mathematical guarantees |
|---|---|---|
| Encoding ablation | One-hot, weak encoding, color first appearance order, constraint degree arrangement | Keep each solution or rename orbit per color |
| Dynamic weighted color changing | Prioritize processing of violations L, increase the weight of repeated conflicts, and incrementally update the cost | Heuristic candidates; final complete inspection |
| Conflict core repair | Pick a grid from the failed frozen combination to unfreeze and reuse the learning clause | Freeze only uses temporary assumptions |
| Color blocking score | Find out which free-grid colors are prohibited for old point pairs of the same color, and prioritize unblocking multiple blocks | Only change the search order, do not add unproven restrictions |
| Minimal hit set fix | Choose the minimal thaw set that destroys all known failed cores | Minimality only for collected cores |
| Greedy hit set repair | Quickly cover failed cores, allowing more grids to be released | Does not advocate the optimal number of unfreezes |

This is a dedicated policy layer on top of the mature CDCL core. Conflict analysis, VSIDS, restarts for unmodified C++
or clause delete implementation. Implicit hitting set, MaxSAT and weighted local search themselves are already
Methods; the current work is specific adaptation, combination, verification and experiment, and there is no novelty conclusion yet.

## 3. Cold start ablation: simply changing the sequence will not yield stable returns.

paired01 using Glucose 4.1, same backend, total wall clock cap per task 5 seconds. Compare each size
5 fixed arrangement seeds. The seeds are permutations of the equivalent formula, not five independent mathematical problems.

| Encoding/sequence | 16×16 number of successes | 17×17 number of successes | 18×18 number of successes |
|---|---:|---:|---:|
| Basic heat | 5/5 | 0/5 | 0/5 |
| Weak encoding | 5/5 | 0/5 | 0/5 |
| Symmetry elimination appears for the first time | 5/5 | 1/5 | 0/5 |
| Constraint degree arrangement | 5/5 | 0/5 | 0/5 |

On 16×16, the median solution time of basic one-heat is about 0.046 seconds; the constraint degree arrangement is about 0.493 seconds.
The initial single-case observation that “degrees rank faster” did not survive this set of retests. The strategy first appeared in
17×17 had one hit, but not enough samples to claim a consistent advantage. All timeouts are pending.

Decision: Do not use "degree sorting" or "fewer clauses" as default improvements, nor reduce the search space directly.
Equivalent to reducing solution time. The above time is only for internal ablation on the same machine.

Original results: ../results/paired01/summary.json, including execution parameters, sequential results and source code snapshots.

## 4. Dynamic weighting: pairing results of four new seeds

First do a 30,000-step trial run with seeds 0–3, and then use it on seeds 4–7 that did not participate in the first round of observation.
The same budget of 500,000 color changes. The initial candidates, noise, and seeds for each pair are the same; the difference is
Whether to add weight to the current violation L every 1000 steps. The starting point comes from the public 20×20 construct extending
21×21, all grids can be modified.

| Seed | Unweighted minimum number of violations | Dynamically weighted minimum number of violations |
|---|---:|---:|
| 4 | 7 | 7 |
| 5 | 7 | 2 |
| 6 | 9 | 3 |
| 7 | 6 | 2 |

The result was 3 wins, 1 draw and 0 losses. The median number of violations dropped from 7 to 5/2. Each run takes about 8–9 seconds.
This is candidate quality evidence under a fixed number of steps, not evidence of the success rate of finding a legal solution; it cannot be converted to
"What percentage is complete". Four seeds are still few and far between, and all rely on the same open source construct.

The two best candidates both contained the full 441 colors and were independently checked to contain exactly two violating L's:

- ../results/local_holdout01/n21_s5_w1000.json
- ../results/local_holdout01/n21_s7_w1000.json

They are illegal close solutions and are not witnesses. Taking the first part as an example, the illegal triplet in zero-based coordinates is
(3,4),(10,4),(10,11) and (14,9),(17,9),(17,12), all have color 0.

## 5. SAT fix: The policy has learned to fail, but has not yet brought about legal new constructions

extension01 takes the upper left 19×19 subblock of the exposed 20×20 and puts it into the four corners of the 20×20,
Compare phase-only, random unfreeze, color-blocked unfreeze, minimum hit set. Total budget per task 8 seconds,
CaDiCaL 1.9.5. All four methods are successful only in the upper left position that originally corresponded to the public structure; the rest are pending.
This is an extended task with a known small structure and cannot be confused with a cold start without input prompts.

candidate01 executes four strategies on the above two complete approximate solutions with only two violations, each for 12 seconds.
All have not been legally resolved. The fixer records the failure reasons and accumulated conflicts, and does not freeze the sub-issues.
UNSAT was mistakenly remembered as the entire 21×21 question UNSAT.

After the recording method is optimized, candidate02 performs a 30-second minimum hit set repair on each of the two candidates. Completed
The collection of 1819 and 1455 failed cores has still not been legally solved. Its currently selected unfrozen collection size
They are 5 and 4 respectively; these numbers are not independently proven to be globally minimally modified.

extension02 compares the minimum and greedy hit sets with the same budget, and only corresponds to the upper left position of the original public structure
Successful, all other positions are pending. The greedy version shows no advantages and cannot be regarded as a proven acceleration strategy.

Decision: Don't treat the fixer's "processed more cores" as "closer to an existence proof". current evidence
Two different risks are exposed: monotonous defrosting is easy to release too many grids; the minimum hit set is easy to stay for a long time
In a very small scope of modification.

## 6. Confirmed engineering performance improvements

The prototype initially reserializes the entire history at multiple locations per round, with the record size growing approximately quadratically with the number of rounds.
Instead, compact JSONL is appended in each round, the full snapshot is throttled to 0.5 seconds, and the initial and final states are forced to be saved.
After the interruption, verify the run_id, continuous round numbers, and existing historical prefixes, and then resume the completed round.

Fixed the same candidates, backends, seeds and 300 rounds of search, three interleaved runs each. all running
Core sequences, hit set sequences, and cumulative conflict statistics are exactly the same. Median total process time:

| Prototype version | Median time |
|---|---:|
| Original full log duplicate writes | 9.746 seconds |
| Throttle snapshots and round-by-round logs | 0.713 seconds |

About 13.7 times is the total time-consuming improvement of the prototype for this fixed workload, mainly from the recording method. it is not
The improvement in SAT kernel reasoning speed is not the acceleration ratio relative to the author's program.

Evidence: ../results/checkpoint01/summary.json. Both the old source code and the new source code have been saved, search
Trajectory consistency was checked item by item.

## 7. Verification and Reproducibility

- In the end, all 52 automatic checks passed; local search passed an additional 250 incremental cost and full recalculations
consistency check.
- The standalone checker only uses the standard library and does not import encoders or SAT packages. It extrapolates a third point from a pair of points in the same column,
Strictly check full size, color, orientation and JSON type.
- Final audit review of 28 legal witnesses (including original paper witnesses and reconstructed examples), 16 close interpretations and
Source code hashes of 8 sets of experimental evidence. The maximum legal size remains 20.
- The operation is performed serially, and other external system loads are not controlled by this experiment. Wall clock includes process startup and
Policy overhead; the conflict budget may be overshoot by the backend, not calling it a hard limit.
- Historical experiments are retained through their respective source/snapshots, and subsequent repairs to the current source code will not overwrite old experiments.
- There is no DRAT/LRAT non-existence proof this time; all resource exhaustion is UNDECIDED.

Audit record: audit01/manifest.json; specific inspection: audit01/verification.json.
These verifications support correctness over a limited range of inputs and do not prove that the algorithm is generally faster.

## 8. Specific research questions that should be addressed in the next phase

Prioritize research on "how to feed back failed cores to the next batch of candidates" instead of just repeatedly expanding the SAT time.
An explicit experiment is to increase the weight of the lattice or L constraints covered by the core when constrained repair fails,
Regenerate candidates; adaptively adjust the repair scale based on recent rounds of failures, unfreeze scope, and overhead.
The current version of local search and SAT repair are still one-way concatenation, and this feedback loop has not yet been implemented.

Key controls must include: pure weighted local search, only phase hints, random release of the same number
Grid, core feedback release. All methods obtain the same initial values ​​and total time, and preprocessing time is also included.
Keep new random seeds and construct independent sources as validation sets. First, test on a more difficult scale with a known solution
Success rate and total time, and then treat 21×21 as a challenge; you cannot rely on all 21×21 timeouts to evaluate the merits.

If you modify the CDCL internal variable activity in the future, you need to create another kernel branch and ablate it separately. current evidence
It is not enough to prove that "changing the solver kernel" is definitely more effective than the domain strategy layer.

## 9. Formal conclusion

PROPERTY (formal): Complete three-color dyeing on [n]^2. It is forbidden to specify the direction and positive integer arm length in this article.
Same color L. CHANNEL USED: C1 precise SAT encoding and heuristic candidate search; no new proofs are carried out for C2 and C3.

WITNESS + CERTIFICATE: inputs/paper20.json is the complete published testimony; there is no 21×21
Legal Witness. VERIFICATION METHOD: verifier.py independently checks pair by pair, and the audit result is PASS.

BEST-KNOWN GAP TABLE: This project is independently certified n_max≥20, so R_3(L)≥21; it is not independent this time
Audit upper bound, the precise gap is unknown. This historical lower bound is not pretended to be the latest verified global optimal value.

VERDICT: Published 20×20 finite existence PROVED; approximate solution search is HEURISTIC; 21×21
Existence and stability SAT performance improvements remain UNDECIDED.
