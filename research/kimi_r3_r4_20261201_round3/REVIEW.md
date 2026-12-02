# Evidence review for round 3

## Review coverage

Three independent layers were used:

1. A mathematical reviewer checked the central-T11 embedding, exact incidence
   identities, strongest direct central floors, the aggregate integer
   relaxation, and the consequence boundary. The reviewer confirmed the
   `c >= 7` uniform bound, its refined form, and the unique equality type. The
   reviewer explicitly rejected treating the identity as an independent saving.
2. A data reviewer located the three distinct archived 17-rainbow words,
   reconstructed their 91 cells and 364 Ls, and independently reported their
   properness and intersection statistics. The same reviewer identified the
   unused round-2 optional CLI defect.
3. `verify_round3.py` independently reconstructed both source inputs, all
   coordinates, the full aggregate relaxation, and every repair evaluation. It
   compared all saved census and repair records and returned `PASS`.

No review layer ran or relied on a new SAT call.

A final read-only implementation review checked enumeration coverage, numerical
consistency, schemas, hashes, mathematical language, and claim boundaries. It
replayed the independent verifier in normal and `-O` modes with output writes
suppressed; both outputs matched the saved verification file byte for byte. Its
only requested corrections were three stale documentation totals and the
source-neighborhood occurrence wording. Those corrections were applied before
delivery; no computational correction was required.

## Evidence status

| Statement | Status | Exact boundary |
| --- | --- | --- |
| Triple-facet L set equals the embedded central T11 | FINITE-CHECKED | 55 cells and 165 directed Ls, compared as literal coordinate sets |
| `n3 = sum(ti)-2t+2n0+n1` | PROVED | Elementary disjoint multiplicity accounting on the three labelled facets |
| `n3 >= 39-2t+2n0+n1` for the parent class | PROVED from inherited facet floors | Necessary condition only; not an independent saving or existence theorem |
| Aggregate minimum central count seven and unique equality type | FINITE-CHECKED | 76 projected integer count vectors; not an enumeration of colorings |
| W0/W1/W2 are proper 17-rainbow T14 words | FINITE-CHECKED | All 364 directed Ls checked independently for each word |
| Three radius-two neighborhoods have minimum 17 | FINITE-CHECKED | Exactly 49,689 source-neighborhood evaluations and 738 proper occurrences |
| Existence of an unrestricted T14 parent with at most 16 rainbows | UNDECIDED | No candidate found locally; no global nonexistence proof |
| T15 extension | NOT ACTIVATED | The required independently checked parent was not found |
| R3/R4 numerical bounds | UNCHANGED | No arbitrary-full-coloring consumer or certificate was supplied |

## Checker details

The independent checker verifies:

- host and facet cardinalities, all host multiplicities, and the central
  coordinate identity;
- both source archive hashes and the exact W0/W1/W2 source rows;
- every witness's total, facet, pairwise, multiplicity, and central counts;
- all 76 projected integer vectors and their labelled facet refinements;
- complete original/one-cell/two-cell coverage for every source;
- every proper histogram, minimum, best coloring, and global aggregate;
- absence of a parent witness when all three parent counts are zero;
- an all-zero T4 negative control.

The verifier uses explicit `need(...)` checks rather than Python `assert`, so
optimization does not remove its tests. The normal and `-O` result files were
byte-identical and their parsed JSON values matched.

## Corrections and non-implications

The round-2 optional `verify_parent_witness.py` CLI has a tuple-indexing defect.
It was not exercised by the round-2 solver runs, and the round-2 results remain
UNKNOWN. The defect is documented rather than silently repaired outside this
round's write scope. No claim about the old production SAT encoder follows.

The new verifier initially used integer keys for a table whose JSON representation
uses string keys. That verifier-only comparison error was fixed; the successful
run then recomputed every finite result. The correction did not modify either
source archive, either experiment script, or any experiment output.

The inherited large enumeration and RUP proof packages were not reconstructed
in this round. They remain upstream inputs, not newly generated evidence. The
main manuscript verifier is not applicable because the shared manuscript was
not touched.
