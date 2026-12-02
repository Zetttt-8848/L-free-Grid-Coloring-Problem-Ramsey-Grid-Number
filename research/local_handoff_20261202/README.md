# Research handoff for December 2, 2026

Start from this branch for the recovered local artifacts and the December 1
Kimi research series. Its base is
`kimi/r3-r4-research-20261201-round4` at
`9e8892e9493611f629c30b3388fc360336f7a2ad`. Begin with the [round 4 handoff](../kimi_r3_r4_20261201_round4/HANDOFF.md).
The handoff describes a checked obstruction for one fixed support. Its scope
is that support, with the general support question still open.

## Other active research branches

| Branch | Entry point |
| --- | --- |
| `codex/swarm-r3-r4-20261126` | [PR 20](https://github.com/Zetttt-8848/L-free-Grid-Coloring-Problem-Ramsey-Grid-Number/pull/20), the reported R3 and R4 numerical comparison checkpoint and exact finite binary-source spans |
| `claude/r4-grid-compatibility-20261114` | Ternary compatibility and the shared completion counting experiments at `deb509763d437cba0ff0fa6e9146ea1a3c32bc1b` |
| `kimi/r4-hybrid-dual-20261116` | [PR 18](https://github.com/Zetttt-8848/L-free-Grid-Coloring-Problem-Ramsey-Grid-Number/pull/18), nonuniform six-square scale duals |
| `codex/r4-local-capacity-round3-20261114` | Earlier finite binary-source capacity transfer, with the verified proof traces and checker |
| `claude/project-routing-20261116` | Agent routing and archived upper-bound run notes |

Use the original theorem, review, and certificate for any mathematical claim.
This handoff inventories files and does not assign new mathematical status.

## Recovered materials

- [Inventory](inventory.json) lists the recovered files and original relative paths.
- `lfree_sat/` contains the historical SAT code, tests, inputs, reports, and results.
- [Independent side-158 audit](../audit_158_20261114/REVIEW.md) includes the
  separate replay artifacts. The earlier matching boundary dependency versions
  are under `audit_158_dependency_snapshot/`, based on local checkpoint `89f9856`.
- `claude_ternary_overlay/` holds local revisions to apply over the pinned
  Claude branch when appropriate. The companion deletion list records the
  local working tree's removals for review. Existing GitHub copies remain
  accessible on Claude's branch.
- `claude_upper_bounds_overlay/` holds one local cross-check script for
  `claude/upper-bounds-20261114` at `4517f60`.
- [Historical coordination records](../r4_coordination_20261114/) include
  previous assignments and review plans.
- `legacy_working_tree/` holds historical workflow/documentation variants.
  Current instructions remain at the repository root.
- Additional Kimi CNFs and variable maps are next to their original results.

All recovered files retain their research status and provenance. Local virtual
environments, installed tools, caches, and duplicate repository archives are
outside the handoff. The source worktrees and existing PRs were preserved.
