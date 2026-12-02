# Bidirectional feedback between SAT failure core and candidate generation

## Implemented behavior

`guided_search.py`Alternate weighted color changing with SAT local repair and preserve conflict learning in the same SAT instance. The candidate colors provide preferences and temporary frozen hypotheses to SAT; the truly unsatisfiable core returned by SAT will enter the next rotation of color scoring and point selection. All cells are always allowed to be modified during the candidate phase.

The underlying constraints are always complete three-color, unidirectional equi-arm L prohibition conditions:

\[
(r,c),\quad(r+d,c),\quad(r+d,c+d),\qquad d>0.
\]

There are no candidate colors that add forced periodicity, extra symmetry, or permanent freezing. So if the frozen core is

\[
C=\{x_{v_1}=a_1,\ldots,x_{v_t}=a_t\},
\]

Full mesh constraints rolled out

\[
\bigvee_{i=1}^t(x_{v_i}\ne a_i).
\]

The candidate generator increases the cost when this set of assignments all match, and can directly select the grid in the core to change color. The color labels retain their original values, and "failed under a certain color" is not mistakenly recorded as "these grids can never appear together." Core is not guaranteed to be minimal.

Before each round of SAT, a grid set covering all current violations L is first unfrozen, so that SAT has the opportunity to discover non-local contradictions. After getting the failed core, select the grid from the core to thaw. The next round of candidates inherits these cores. No cores are generated on timeout; empty cores only report the solver's uncertified global UNSAT conclusion, never as a new lower bound or proof of non-existence.

## A non-local core that can be understood independently

In the 3×3 candidate, the central grid is temporarily unfrozen, and the remaining six items are assigned as follows, with coordinates starting from 0:

| Center excluded color | Assignment of two frozen grids |
|---|---|
| 0 | (0,0)=0，(1,0)=0 |
| 1 | (0,1)=1，(1,2)=1 |
| 2 | (2,1)=2，(2,2)=2 |

Each pair forms a target-directed L with the center, and all three colors at the center are therefore excluded. Just changing the center repeatedly is useless; at least one of the six peripheral assignments must be changed. The program extracts this six-assignment core from the real SAT call and confirms that there is no completion using independent exhaustion. This is the specific guidance that failure core can provide.

## Cost and implementation

`core_feedback.py`Keep reference implementation for ease of inspection; used by default`core_feedback_fast.py`. The latter changes the core cost difference of a single color change to a constant time table lookup. When there is zero mismatch in the core, the designated color of each member incurs a cost; when there is one mismatch, only the color of the mismatch incurs a cost; when there are more than two mismatches, it is impossible to rematch the core with one color change.

The actual execution of the color change still requires updating the correlation core; this is not a constant time algorithm for the entire search step. Additional mismatch sets occupy memory. A maximum of 512 cores can participate in scoring, and duplicate cores can be increased to the upper limit; cores that have not entered the scoring pool are still saved for review. This capacity strategy only weakens the heuristic and does not change the mathematical constraints.

Both implementations undergo random incremental status checks, a complete recalculation of all cell color change costs, and a fixed 21×21 search trajectory comparison. The latter is run for 20,000 steps, with candidate, core, unfreeze selection, and SAT decisions consistent with conflict counts. Full checkpoints are throttled to approximately every 0.5 seconds; this is the save frequency limit and snapshot age is not guaranteed when blocking solves.

## Experimental caliber

The three groups use the same initial data, seeds and working wall clock budget, and run in serial random order:

1. `local`:Dynamic weighted color change.
2. `no_feedback`: Adds the same SAT fix, core extraction, and unfreeze expansion, but does not use the core for candidate scoring or point selection.
3. `feedback`: Complete two-way feedback.

The main indicator is the complete legal structure independently verified and its time consumption; the number of remaining violations is only used as an auxiliary indicator. Record the number of real feedback point selections, the number of score changes, core recurrences, and the time spent at each stage. Seeds are different search trajectories for the same mathematical problem, not independent mathematical instances. There is a 2-second hard cap on process completion outside of the fixed working time; not-found constructs are not interpreted as UNSAT.

first group`feedback_extension01`is an exploratory experiment to discover scoring and saving overhead, using the original scoring implementation and a complete snapshot of each round. Subsequent experiments use cache scoring and throttling snapshots without mixing data from the two implementations into one strategy speedup ratio.

## Actual measurement results

2026-10-12 This machine completed 39 bounded runs: 12 early explorations and 27 final implementation comparisons. Parameters are fixed before the start of each experimental batch, and source code and input are archived batch by batch. In the end, all three groups used the backend soft limit of 2,000 color changes per round, up to 16 SAT calls, and 1,000 conflicts each time; the core initial weight was 8, the direct core selection probability was 0.35, and the pool capacity was 512. The processes run serially in random order with random seed 86109.

In the table below, the residual vectors are arranged in the order of the listed seeds; 0 is the legal construction.

| Experiments and budgets | Purely local | No feedback no_feedback | Core feedback feedback |
|---|---|---|---|
| 20→21 extension, seed 14/15/16/17, 8 seconds | 3/2/2/5 | 3/2/3/5 | 5/4/3/5 |
| Random 17×17, seed 20/21/22, 6 seconds | 1 / 0 / 0 | 1 / 0 / 2 | 2 / 1 / 2 |
| Two existing 21×21 residual 2 candidates, seed 5/7, 8 seconds | 2 / 2 | 2 / 2 | 2 / 2 |

These results do not show any speedup with the current feedback strategy. The complete construction success numbers of 17×17 are 2/3, 1/3, and 0/3 respectively; the three successful records all come from the partial color change stage. In the final 21×21 extended batch, the feedback relative to no feedback is that the residuals are worse twice and the same twice. The existing approximate solutions have not been improved, and no legal construction of 21×21 has been found.

Feedback did go into decision-making: the feedback group in the final three batches selected points directly from the failed core 655 times and changed the lowest-cost candidate set 23,229 times. These two types of events may occur at the same step and cannot be added together to explain the number of different steps. There were another 272 direct point picks and 8,014 rating set changes in early exploration. What is recorded here is the heuristic effect, not the search efficiency indicator.

The overhead is still significant: for the final 21×21 extended batch, the median number of color-changing steps within 8 seconds are 513,408, 398,592, and 215,040 respectively. The cached version already avoids traversing the associated core for each score, but maintaining core state, extracting cores, and saving records still takes time. The number of steps on different trajectories cannot be directly converted into a solution speedup ratio.

All batches of a total of 47,504 SAT repair calls returned "Current Freeze Condition Not Satisfiable"; none resulted in a complete SAT repair model, and none ended with budget exhaustion. This result indicates that the current per-round defrost depth and switching rules do not bring SAT repair to a successful stage. It does not prove that increasing the thawing depth is necessarily effective.

The complete original record is at:

- `results/feedback_extension01/summary.json`: Exploratory experiments with raw scoring and snapshot implementation.
- `results/feedback_extension02/summary.json`: Final extended control.
- `results/feedback_random17/summary.json`: Smaller solvable grid comparison.
- `results/feedback_frontier01/summary.json`: Comparison of two known close solutions.

These records are not mixed with the speedup ratio of the previous stage, nor do they change the known lower bound accordingly. The remaining 2 violations of 21×21 are still approximate solutions and cannot be considered an almost complete proof.

## Independent verification and scope of application

`feedback_evidence_audit.py`Search programs, core cost modules, or raw coders are not imported. It reconstructs the full CNF and reverifies the saved cores piece by piece with Glucose 3; the search uses Glucose 4. Candidate residuals are recomputed by an independent pure Python checker, and SHA-256 of the source code and input is checked against the archive. Review of both solvers still relies on the SAT implementation and is not a replacement for the global UNSAT certificate verified by the proof checker.

This round of review is PASS: 85 tests passed, 39 running records, and 44 archived source codes/inputs passed the inspection; 47,181 core records were saved, and after cross-run deduplication, the number was 46,889, all of which passed the unsatisfactory review of another encoding and backend. 3 full 17×17 testimonials independently inspected L-by-L. Audit list and file hash see`reports/feedback_audit01/manifest.json`, please see the same catalog for specific verification results.`verification.json`。

You can review the command (run it in the project directory first; the new experiment directory must use a new name):

```text
python -X utf8 -m unittest discover -s tests -v
python -X utf8 feedback_evidence_audit.py --runs feedback_extension01 feedback_extension02 feedback_random17 feedback_frontier01 --output reports/feedback-recheck.json
python -X utf8 feedback_benchmark.py --run-id feedback-new-seeds --family extension --seeds 30,31,32,33 --seconds 8 --epoch-steps 2000
```

## Next experiment to differentiate between causes

The current version is retained as an experimental strategy and is not intended to replace the purely local search baseline. In the next round, a feedback/no feedback comparison of the same number of steps should be done first to distinguish between "direction change itself is harmful" and "overhead leading to less walking"; then only enable core feedback when there is no improvement for a long time, and compare its impact on early success trajectories. In order to solve the problem that SAT always stays in the frozen contradiction, an adaptive unfreezing depth control can be set up. The three changes should be ablated separately, rather than being modified together and then attributing all improvements to one item.

This is a problem-specific strategy layer on top of mature CDCL, without modifying its C++ conflict analysis core, nor claiming originality in the idea of ​​core-guided search per se. Whether it has a research contribution should be judged by a larger range of replication experiments with pre-fixed parameters and comparison with existing methods.
