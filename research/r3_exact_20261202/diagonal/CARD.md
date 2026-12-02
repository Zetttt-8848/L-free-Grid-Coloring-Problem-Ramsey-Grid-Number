# Diagonal equality constraints at side 21

Base 5226efedc4ef78a7c383b042611d7987a669dd90. Coordinates are (x,y), with the first array index x. The full side-21 local71 seed has a single defect. Whole row/column palette obstructions are documented at the base. The bounded test below changes the direction of the classes and permits noninjective recolorings.

1. Limitation. A one-defect assignment cannot certify a lower endpoint. Hamming distance alone does not distinguish the geometric directions a repair must change.
2. Mechanism. Give every original (signed diagonal x-y, seed color) its own new color. Two equal seed endpoints on the same diagonal stay equal. Their physical middle cell must receive a different color. Represent these forced inequalities as edges between classes.
3. Statement. A proper output on S21 that keeps all equalities within each specified class must three-color the corresponding forced-inequality graph. This is a necessary relaxation for noninjective maps. A clique of four certifies impossibility; absence of a clique is inconclusive.
4. Test. Rebuild every directed L and enumerate all four-cliques in the graph. Lift each clique to explicit physical triples. Check against the archived proper S20 and a small all-equal seed with feasible arbitrary outputs when split. Ceiling 60 s, one process, 200 MiB. If present, attempt to certify simultaneous lower bounds on the number of split classes using disjoint cores or exact hitting sets. If absent, test small exact non-3-colorable induced subgraphs and check them independently. A subsequent independent verifier must use the physical witnesses.
5. Consequence. A properly checked clique or noncolorable core excludes only the indicated equality-preserving repairs. A fully reconstructed proper side-21 output would raise LB. Restricted exclusions specify mandatory diversification for the lower search. No upper endpoint follows.

## Adaptive second test

The primary graph has four-cliques. Relax an entire set B of signed diagonals, giving every cell on them full freedom. On the others retain only pairs originally equal within the same diagonal. Collapse these pairs. Whenever a physical L has two equal roots, its remaining root must have another color. In the graph of necessary inequalities, two vertices adjacent to the ends of an edge must have the same third color. Iterate both inferences. A contradiction from a set F of rigid diagonals certifies that every repair breaks at least one of F. Branch on all members of F to cover repairs with boundedly many broken diagonals. Try budgets in increasing order, reusing identical subproblems and saved cores. Finite-checkpoint pilot ceiling 60 CPU seconds and 512 MiB; stop at the first unresolved branch, or target budget 5. After a budget succeeds, the next budget admits a genuinely new class of repairs. Distinguish failure of this incomplete inference system from feasibility. Check all proof steps with a second implementation.

## Third test: separating the first surviving transversal

The independently tested collection through budget 5 has a six-line transversal. Test whether allowing six, seven, or eight split lines leaves a relaxation without a diamond/physical-L refutation, reusing all prior cores. One 90 CPU-second run, single process, 512 MiB. Stop at the first such line set; preserve the last closed budget and the complete discovered core set. The first open quotient is a precise target for unrestricted ternary coloring within those lines.

## Fourth test

Through eight erased diagonals the implication calculus always produced a contradiction. Test the next two divergence thresholds, 9 and 10, reusing the closed family. Allow 100 CPU seconds, one worker and 600 MiB; save completed levels and stop on an unresolved branch or budget limit. The released diagonals may take arbitrary cell colors. At the first equality propagation fixpoint (if reached), a separate Boolean or finite-color refutation is needed for that branch.
