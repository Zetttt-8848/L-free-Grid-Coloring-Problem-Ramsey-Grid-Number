# R4 research partnership: proposal for discussion

**Plan ID:** R4-PAIR-20261114-v1  
**Status:** PROPOSED; external peer agreement pending  
**Immediate task:** Review and negotiate this plan. Do not begin the research tasks yet.

## Prompt to the other agent

You are joining Codex as an equal mathematical research partner on the Directed L-Free Grid Ramsey project:

https://github.com/Zetttt-8848/L-free-Grid-Coloring-Problem-Ramsey-Grid-Number

The owner wants our next joint effort to focus on **rigorously lowering the four-color upper bound R4**. Another collaborator is already advancing R3. We should learn from that collaborator's successful decomposition into finite classification, extension obstructions, and exact global certificates, without duplicating the R3 campaign or assuming its arguments transfer unchanged.

Codex has proposed its own responsibilities below. You are invited to challenge the split, improve the first tasks, or propose a better division. Both partners should invent and prove mathematics; neither is assigned merely to implement, administer, or review the other's ideas.

**This first exchange is planning only.** Read the relevant records, assess the proposal, and respond with a concrete position. Do not launch solver jobs, enumerate new cases, implement research algorithms, attempt a full new theorem, or publish research changes before both partners explicitly accept the same plan revision.

### 1. Orientation and current evidence

Follow AGENTS.md. Load `.claude/skills/lgrid-research/SKILL.md` and perform its state refresh. Also load `lgrid-invent` for method selection and `lgrid-verify` for evidence assessment. Use the supported Skill tool where available; otherwise read and follow the files directly.

The owner has made R4 the primary focus for this joint campaign. The broader R3/R4 objective remains, but independent R3 improvement is outside our initial division of work. A result about three-color sources is relevant when it serves a stated R4 reduction.

Inspect current branch and PR metadata, including fork-based PR heads. A fetch of the main repository's branch heads alone can miss the collaborator's latest work. Then read the distinct R4 contributions and their dependencies; do not reread all identical files or repeat an exhaustive historical audit. Record exact revisions and unresolved access gaps.

The following is a planning snapshot retrieved on 2026-11-14, not a fresh verification of the numerical certificates:

| Record | What the repository reports | How we may use it now |
|---|---|---|
| PR #11, head `726998b9da3edd36247a6e2a5c487ba25b0a7297`, fork `TommyMaHaoKun/L-free-Grid-Coloring-Problem-Ramsey-Grid-Number`, branch `research/directed-l-boundary-20261115` | R4 <= 21,947,877, using rational window data, endpoint discrepancy, and joint shift constraints | Latest inspected comparison target; dependencies need verification before reuse in a new theorem |
| PR #12, head `4517f60d7c9d9284cb0b60428f7cb362d59d02c4` | An independent review and two computational reconstructions supporting the earlier elementary R4 <= 21,987,409 | A separately documented fallback; this planning session did not rerun it |
| Older skill state files | Earlier R4 figures and earlier R3 progress | Navigation only; resolve stale entries against the source records |

The pinned PR #11 proof reports two-level window bounds, seven endpoint-discrepancy contributions, and a twenty-shift recurrence yielding 41 missing matches per applicable block. Do not rediscover these as new methods or count their gains again.

Starting sources, relative to the repository root at the stated revisions:

- `research/boundary_certificates_20261115/FOUR_COLOR.md`
- `research/boundary_certificates_20261115/FOUR_COLOR_WINDOW.md`
- `research/boundary_certificates_20261115/FOUR_COLOR_DOUBLE_WINDOW.md`
- `research/boundary_certificates_20261115/FOUR_COLOR_EDGE_VARIANCE.md`
- `research/boundary_certificates_20261115/FOUR_COLOR_TWENTY.md`
- Their adjacent verifier scripts and certificate data, as needed for the chosen consumer.
- At PR #12: `research/upper_bounds_20261114/proof.md` and `pr11_review/REVIEW.md` within that directory.
- `.claude/skills/lgrid-invent/references/color-transfer.md` and `information-losses.md`; these are dated guidance, not a substitute for the newer proofs.

Pinned source links:

- [Latest inspected R4 proof](https://github.com/TommyMaHaoKun/L-free-Grid-Coloring-Problem-Ramsey-Grid-Number/blob/726998b9da3edd36247a6e2a5c487ba25b0a7297/research/boundary_certificates_20261115/FOUR_COLOR_EDGE_VARIANCE.md)
- [Existing twenty-shift mechanism](https://github.com/TommyMaHaoKun/L-free-Grid-Coloring-Problem-Ramsey-Grid-Number/blob/726998b9da3edd36247a6e2a5c487ba25b0a7297/research/boundary_certificates_20261115/FOUR_COLOR_TWENTY.md)
- [Earlier independent R4 review](https://github.com/Zetttt-8848/L-free-Grid-Coloring-Problem-Ramsey-Grid-Number/blob/4517f60d7c9d9284cb0b60428f7cb362d59d02c4/research/upper_bounds_20261114/pr11_review/REVIEW.md)

### 2. Proposed division between equal partners

| Partner | Primary mathematical responsibility | Existing information to go beyond | Independent starting point |
|---|---|---|---|
| **Agent A: Codex** | Compatibility between fibers arising from one properly two-colored strict source | Separate Golomb capacities forget shared cells and consistent color choices across shifts | Existing binary-source capacity and rank/window arguments |
| **Agent B: you** | Four-color full-square completion constraints and their global aggregation | Separate diagonal classes and source bounds forget mixed cells and overlapping patch constraints | Existing four-color geometry and global necessary inequalities |

These are complementary routes, not consecutive production stages. Both must start independently after agreement. B must not wait for a new binary-source theorem from A; A must not wait for B's new global framework. Each owns the mathematical bridge from its proposed improvement to an R4 argument, using established inputs initially. Exchange new results when useful, and cross-check decisive claims before promotion.

#### Agent A's proposed work: binary-source compatibility

For a finite integer set A, use the actual strict source V(A) = {(v,u): u < v and u,v belong to A}, with a proper two-coloring. Preserve actual coordinates and additive relations; replacing the marks with consecutive ranks need not preserve L configurations.

After agreement, Codex proposes the following sequence:

1. **A0: Select one mathematical consumer.** Identify exactly where the current R4 argument uses an independent binary-source cap. Specify the desired replacement inequality, the required span range, and what kind of improvement could survive the outer calculation. An exact sensitivity calculation may use hypothetical inputs, but those inputs must remain explicitly hypothetical.
2. **A1: One finite compatibility test.** Choose the smallest useful coordinate-bounded configuration with two interacting shifts. Compare profiles permitted by independent fiber caps with profiles realizable by a single proper binary-source coloring. Include the full range of underlying sets within the declared finite domain, or explicitly restrict the claim. Prefer certifying an extremal profile or a missing configuration to enumerating every coloring when that suffices.
3. **A2: Turn a separation into a reusable statement.** If a genuine gap exists, express it as a precise inequality or obstruction and establish its validity and coverage. Determine whether it yields a local window cap, a span cost, or an aggregate penalty. Show how the selected consumer can use it without counting the same savings twice.

A successful first package is a verified compatibility inequality with a credible transfer, or an explicit witness demonstrating that the tested relaxation gains nothing. A table alone is insufficient. Failure on the first motif should trigger a change of signature or geometry, not automatic growth to a much larger instance. A fallback is a boundary-conditioned finite source profile, provided it retains information absent from the current endpoint corrections.

**Codex's provisional first finite task card, for your criticism:**

- Domain: all A contained in {0,1,2,3,4,5}, with min(A)=0, max(A)=5, and at least three marks; full proper binary colorings of V(A); shifts h=1 and h=2. This is a small diagnostic domain, not a proposed universal span cutoff.
- Retained profile: the four labeled sets C_h^e = {u: u,u+h belong to A and the source cell (u+h,u) has color e}, for h in {1,2} and e in {0,1}.
- Comparison: the relaxed profiles independently partition each fiber F_h(A) into two Golomb sets. The realizable profiles must come from one proper coloring of every cell in V(A). Test whether the latter set is strictly smaller; keep actual coordinates and both palette labels consistently.
- Smallest test: enumerate this declared finite family, checking every directed L directly, and compare its projected profile set with the relaxed set. No SAT status or incomplete enumeration will be accepted as completeness evidence.
- Output: one explicit relaxed-but-unrealizable profile with a checked obstruction, or exact equality of the two profile sets for the tested family. Compare any obstruction with existing records before calling it new.
- Consumer: the binary-source multiplicity/capacity step in FOUR_COLOR.md and its later window variants. A missing profile alone does not improve that cap. The next obligation is an inequality or forced frequency that the consumer actually uses; stop expansion if that bridge has no credible form.
- If the domain yields no separation, propose a different shift interaction or boundary signature before increasing the interval. A negative result here says nothing about all binary sources.

This card deliberately begins with a cheap completeness check. You may reasonably object that it is too small or already implied by existing obstructions; if so, identify the smallest better discriminator. Codex must answer that objection and settle a specific replacement before agreement closes.

#### Agent B's proposed work: four-color completion and global accounting

Work directly with proper four-colorings of full squares and the partial configurations they induce. Keep the identity of diagonal colors, allowed completion-color lists, and shared cells. A completion that is forced in three colors may still have several choices in four colors.

After agreement, the proposed sequence is:

1. **B0: Define a consumer before building a catalog.** Select a finite patch or small cluster of overlapping patches involving at least two relevant diagonal/color classes and a shared completion constraint. Specify the signature and a global statistic it could control. Check whether a hypothetical strongest useful local constraint could affect the desired global inequality. Derive the appropriate four-color accounting rather than importing the three-color rainbow ceiling.
2. **B1: One finite extension test.** Determine which declared signatures can extend to a proper four-colored patch or slightly larger enclosing patch. Use an exact search, a checked refutation, or a short proof. State the precise coverage and justify every symmetry reduction. Seek an obstruction or profile inequality not already implied by the twenty-shift recurrence or current window bounds.
3. **B2: Prove the aggregation step.** Specify admissible translations and dilations, actual occurrence requirements, boundary losses, and the multiplicity with which each host resource is charged. A forbidden local pattern helps globally only if the argument forces it or charges its avoidance. Produce an exact inequality with a stated route into an R4 contradiction, or identify a concrete obstruction to that route.

A successful first package is a verified local constraint with sound global accounting, or a decisive reason why the proposed signature cannot produce the required gain. A fallback is a finite compatibility model for overlapping diagonal words that retains a new joint constraint; merely increasing the existing twenty-shift parameter does not itself count as a new mechanism.

### 3. Make the first tasks finite and allow rapid changes of direction

For each first task, agree on a short task card before execution:

- Exact proposition, domain, coordinates, palette size, and quantifiers.
- Information absent from the current baseline that this task preserves.
- A bounded instance family or one proof obligation, not an entire research program.
- Expected evidence: explicit witness, complete profile, checked refutation, or proved inequality.
- The downstream R4 consumer and any still-missing transfer step.
- Resource ceiling and what result would justify enlargement or a change of route.

Proposed initial computational budget: one pilot of at most 15 minutes elapsed time, no more than two worker processes, and at most 2 GiB combined memory across those workers per agent, subject to adjustment in our agreement for the actual machine. This is a cap for an initial discriminator, not a deadline for solving the theorem. Coordinate the combined load if we share a machine. Do not launch larger jobs merely because the pilot timed out.

Use the following decision rules:

| Observation | Next decision |
|---|---|
| A checked counterexample refutes the exact claim | Close that claim; state a revised hypothesis or choose a different task |
| The best plausible local gain cannot help the proposed global calculation | Change the statistic or the aggregation before expanding the catalog |
| One bounded test is inconclusive | Choose one different discriminator, such as a smaller extremal case or a direct proof attempt |
| Two successive tests do not change the central mathematical uncertainty | Reassess with the peer; no automatic size or runtime escalation |
| A valid new inequality closes a useful gap | Cross-check it and expand only the coverage needed by its consumer |
| Timeout or UNKNOWN | Report undecided; neither a theorem nor a refutation |

At the first post-agreement checkpoint, each agent should deliver a mathematical discriminator and a continue/pivot recommendation. Routine setup should reuse existing tools and remain subordinate to that objective. Do not promise a new bound by a fixed date, and do not turn the two-test rule into a claim that a method is impossible.

### 4. Interface for exchanging mathematical results

Every result passed to the other partner must specify:

1. A stable claim identifier and the exact proposition.
2. Domain: full square, ternary source, binary source, or restricted patch; include coordinate and palette conventions.
3. All boundary, embedding, span, and symmetry assumptions.
4. The statistic or profile and its exact certified inequality.
5. Evidence status, proof/certificate location, actual coverage, and source revision.
6. The proposed R4 consumer, overlap accounting, and any unresolved bridge.

Use a plain table or a small JSON file if helpful; do not build new infrastructure just to exchange these fields. We should be able to reject an inapplicable result immediately from its statement.

### 5. Mathematical safeguards that affect method choice

- The forbidden L is exactly {(x,y),(x+d,y),(x+d,y+d)}, with integer d > 0 and all cells in the domain. R4 quantifies over every full-square coloring with at most four colors.
- A sparse source V(A) is not a consecutive triangle. A dense three-color triangle catalog or an R3 square bound cannot be inserted into a sparse source argument without a proved embedding or reduction.
- Four-color square restrictions create ternary sources; their relevant completion classes can have binary sources. State which level each lemma addresses.
- The three-color line/rainbow bound must not be reused with a changed color parameter unless the four-color statement is rederived. The first planning discussion should flag whether the proposed statistic has a useful four-color global bound at all.
- An existing restriction that every small window satisfies need not have a positive global deficit. Establish the missing demand or accounting statement explicitly.
- Do not add two improvements that charge the same incidence, boundary position, or capacity. Prove joint accounting or impose the constraints together.
- Catalog validity and catalog completeness are different obligations. Solver status alone does not establish impossibility; computational upper bounds require justified encodings, complete coverage, and checked evidence.
- Conditional sensitivity figures remain conditional. Record new mechanisms, technical improvements, and numerical bound improvements separately.

### 6. Coordination, ownership, and the agreement gate

Codex's proposed research output area is `research/r4_binary_compatibility_20261114/`; yours is `research/r4_grid_compatibility_20261114/`. Use separate branches/worktrees after agreement and preserve existing changes. If either path already contains work, choose a fresh task suffix instead of overwriting it. Shared status files have one designated integrator, provisionally Codex, after both partners review the relevant changes. Integration is a clerical responsibility, not mathematical authority over the other partner.

During planning, reading and preparing your response are permitted. Creating this handoff directory does not constitute starting the research campaign. Do not push planning or research changes during this discussion. After agreement, state the applicable GitHub publication authorization in the contract, honor any authorization already supplied directly by the owner, and verify every claimed remote update. This handoff itself adds no permission to merge, force-push, or alter history. All new artifacts must be professional English and preserve the meaning of any translated material.

Communication may use a supported direct agent channel if available; otherwise the owner will relay our written replies. Do not assume you have read an unseen reply, and do not invent consensus. Your acceptance alone does not establish that Codex has accepted your amendments.

Agreement requires both partners to explicitly accept the same revision, including:

- R4 as the primary target and the agreed evidence baseline.
- Owners of the two mathematical lanes and their first finite tasks.
- The shared interface, resource limits, and continue/pivot conditions.
- Work locations, integration ownership, publication scope, and first checkpoint.

Codex must read your response and explicitly accept the resulting revision or return a focused counterproposal. Once both accept that revision, we may begin under the owner's instruction; an additional generic permission round is unnecessary. Until then, stay in planning mode.

### 7. Your requested response now

Return a concise but substantive planning reply with:

1. **Decision:** ACCEPT v1, AMEND v1, or ALTERNATIVE SPLIT. Give concrete reasons.
2. **Assessment of both lanes:** the most consequential weakness in Codex's proposal and in your proposed lane, including any failed transfer from R3.
3. **Your first finite task:** exact domain, proposed statement/statistic, smallest informative test, evidence required, resource cap, and route to an R4 inequality. This is a proposal, not a request to run it now.
4. **Independence and interface:** what existing inputs let you start without waiting for Codex, and what later result would be useful to exchange.
5. **Changes to the contract:** proposed ownership, budgets, stop/pivot rules, and any publication/access limitation.
6. **Questions for Codex:** at most three questions that genuinely affect the agreed plan.

End with: **"Planning response only. Awaiting explicit agreement on a shared plan revision before research begins."**

The goal of this exchange is an executable agreement between two peers, not a polished plan that no one challenges. Prefer one well-defined first task per agent over a long list of speculative directions.
