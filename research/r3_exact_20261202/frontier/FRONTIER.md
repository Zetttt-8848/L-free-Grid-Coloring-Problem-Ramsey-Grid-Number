# December 2 frontier

Working interval: **21 <= R3(L) <= 138**. The target is a verified proper square and an impossibility certificate on the next side. The mathematical domain is S_n with coordinates (x,y) in zero-based order. The directed triple is (x,y), (x+d,y), (x+d,y+d) with positive integer d. A consecutive sub-square inherits properness.

| Material source | Fixed commit / package | Actual use |
|---|---|---|
| Origin handoff, Codex | codex/research-handoff-20261202, 5226efedc4ef78a7c383b042611d7987a669dd90 | Research base, archive, prior reports, code, orientation and scope. |
| Numerical upper proof, PR 20 | codex/swarm-r3-r4-20261126, 3679a030cb3858168945efd9d5b4569ebe37cb35 | Replayed the side-138 full-square checker on byte-identical package from the handoff. Exact margin 1,659,966,634, including 26,345 ambient witnesses, 39 allowlisted patches. Inherited catalog completeness and patch refutations were not regenerated. Nine vendored files are pinned to d18a9650826e8c2e3e87c90a2480fda738a4afba. |
| Complete side-20 witness | Handoff, .agents/skills/directed-l-grid-research/assets/paper20.json | Replayed checker. Among 2,470 Ls, zero monochromatic; 400/400 cells. |
| Lower seed and prior exclusions | Handoff, research/coupled_budget_20261108/lower/runs/local71.json and research/boundary_certificates_20261115/{REPAIR_21,RECTANGLE_20_21,RECTANGLE_LINE_BOUNDS,LINE_PALETTE_OBSTRUCTIONS}.md | One defect. Old Hamming-distance floor 18. Existing row+column permutation and fixed-rectangle exclusions are constraints on their inputs. Historical SAT archives include repair, local search, core feedback, and cold starts. |
| Local rainbow conclusions | Handoff, research/weak_triangle_20261123/{ORDER14_MIN15,ORDER14_EXTENSIONS}.md | Inherited 15 <= r14 <= 17 and r15 >= 16. An improved local floor needs a full-square consumer. |
| Kimi equality-type research | kimi/r3-r4-research-20261201-round4, 9e8892e9493611f629c30b3388fc360336f7a2ad | Read reports of rounds 1-4. Earlier bounded T15 and T14 solvers returned UNKNOWN; one fixed T14 support excluded with four prescribed triples. This run studies translated local rules and a universal inequality outside its 16 selected positions. |

## Open questions and independent lanes

Can a proper side-21 square escape the one-defect seed by preserving row structure, by preserving diagonal equality classes, or by moving the defect at bounded cost? Use different hypotheses in lower/, diagonal/, and construct/. At side 137, which retained physical placements carry excess load under the inherited weights? Quantify area actually recovered by individual local floors and overlapping line constraints in upper/consumer/. The independent upper/geometry/ lane studies the multiplicity and force of literal oriented support implications.

All source owners above are identified from the pinned research tree and GitHub. This group uses a separate branch and distinct scopes; no external collaborator contact or ownership agreement is assumed. Upper and lower claims must have separate, literal S_n consumers. See branches.txt (includes the symbolic origin/HEAD alias) and open_prs.tsv. The repository's result index, information-loss and obstruction references, open problems, historical handoff, and primary packages are used for routing; branch enumeration is not a claim of proof review. The side-137 historical working-set LP diagnostic 1.049678 is distinct from any exact evaluation of transported weights.

## Replay from repository root

    python .agents/skills/directed-l-grid-research/scripts/check_coloring.py .agents/skills/directed-l-grid-research/assets/paper20.json
    python research/r3_side138_20261126/verify.py

Logs are lower20.json and upper138.json. Absolute time in the last field of upper138.json is machine dependent.
