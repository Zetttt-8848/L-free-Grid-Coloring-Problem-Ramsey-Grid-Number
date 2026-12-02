# Frontier review for the 2026-12-01 round

## Base identity

- Repository: `Zetttt-8848/L-free-Grid-Coloring-Problem-Ramsey-Grid-Number`.
- Selected base: `codex/swarm-r3-r4-20261126`.
- Full base commit: `3679a030cb3858168945efd9d5b4569ebe37cb35`.
- New branch: `kimi/r3-r4-research-20261201`, created at that commit.
- Reason: PR 20 is the newest open research head found after listing all 24
  remote branches and all 19 open pull requests returned by the connector.
  `main` remains an older literature-oriented snapshot.

## Read coverage

Read in full from the base or governing local skill copies:

- `AGENTS.md`.
- `.agents/skills/lgrid-kimi/SKILL.md` and
  `.agents/skills/directed-l-grid-research/SKILL.md`.
- `.claude/skills/lgrid-research/SKILL.md`, `references/state.md`, and
  `references/obstructions.md`.
- `.claude/skills/lgrid-invent/SKILL.md` and
  `references/information-losses.md`.
- `.claude/skills/lgrid-verify/SKILL.md`.
- `research/r3_side138_20261126/README.md`.
- `research/r4_mcf_minimax_20261126/README.md`.
- `research/weak_triangle_20261123/ORDER14_MIN15.md`.
- PR 20 summary and changed-file inventory.

The PR 20 theorem reports and certificates are the authorities for inherited
claims. The connector returned no GitHub reviews, no PR comments, and no commit
status checks for PR 20; its "reviewed in repository" label therefore refers to
the in-process evidence described by the base, not to a visible GitHub review.
This review does not assert that every proof object or every historical package
has been independently audited. The previous Kimi packages are being checked
separately for route duplication before WP2 is activated.

## Inherited numerical checkpoint, not a result of this round

| Color count | PR 20 claim | Evidence named by the base | This session's status |
| --- | --- | --- | --- |
| Three colors | `R_3 <= 138` | `research/r3_side138_20261126/verify.py` and exact certificate | Local standalone rerun PASS: `J_lower = 999,999,932,278`, `V_upper = 998,339,965,644`, margin `1,659,966,634`; 3,108 rules, 23 caps, 39 allowlisted patches, 26,345 checked square witnesses. |
| Four colors | `R_4 <= 21,947,741` | `research/r4_mcf_minimax_20261126/verify.py` and vendored exact certificates | Local run exceeded the tool time limit after the initial window-table stage. TIMEOUT, not PASS and not a mathematical failure. |
| Binary-source auxiliary input | Exact spans through 16 marks | `research/binary_source_spans_20261126/verify.py` and explicit witnesses/refutation trees | Pure-Python local run exceeded the tool time limit after digest/self-diagnostic and witness stages. TIMEOUT, not PASS and not a mathematical failure. |

The inherited bounds are therefore used only as the base research context.
No new bound is inferred from the partial local reruns.

## Documentation inconsistency for handoff

PR 20's summary and the base state table give the exact binary-source sequence
through `e_16` ending in `27`, while the R4 README section 2.1 and its section
3 table print the sequence ending in `26`. The dedicated binary-source README
gives `e_16 = 27`, and `witnesses_k2_k16.json` explicitly records
`"k": 16` with `"min_span_e_k": 27`. The independent witness audit in
`WITNESS_AUDIT.md` verifies existence and properness of the displayed span-27
object, hence `e_16 <= 27`, but does not exclude a span-26 object. Aligning the
R4 README with `27` is therefore a correction to match the upstream package's
separately certified exact-span claim, not an independent minimality result of
this audit. The complete refutation-tree check remains unfinished locally. The
upstream package is left unchanged, and this documentation handoff is not a new
mathematical result.

## Route ledger and exclusions

- Codex's current head already contains full-square shifted-triangle coupling,
  exact binary-source spans through 16 marks, min-cost-flow Farkas duals, and
  three-segment outer matching. Re-tuning those tables is not the default Kimi
  task.
- Earlier Kimi rounds refuted palette-quotient block scaling Q3a and the
  two-diagonal product-class reduction O1. Those exact statements are not
  renamed and rerun.
- Explicit proper four-colorings with zero rainbow directed Ls block the direct
  small-square rainbow premise through order 10. No positive-rainbow premise in
  that range is assumed.
- Claude's ternary grid compatibility and MS* route and Codex's binary-source
  capacity/collision route remain outside this round's write scope.

## Current gaps kept explicit

For R3, the base identifies `r_15 >= 17` as a possible next local input for a
side-137 attempt. Proving that local statement would not by itself prove
`R_3 <= 137`; the full-square certificate must still be reconstructed and yield
a positive exact margin. The present proved local floor quoted by the base is
`r_15 >= 16`.

For R4, no new structural candidate is activated merely because a small search
is available. A candidate must first escape the recorded counterexamples and
name its full-square consumer and quantitative consequence.

## Environment notes

Direct Git fetches failed twice at the transport layer. The exact base archive
was instead downloaded from GitHub's codeload endpoint at the full commit and
used read-only as the local research snapshot. The pre-existing primary working
tree contains unrelated uncommitted changes and has not been switched, cleaned,
or otherwise modified.
