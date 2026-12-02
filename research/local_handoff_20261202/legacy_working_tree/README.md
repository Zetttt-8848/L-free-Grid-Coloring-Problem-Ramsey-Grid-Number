# Directed L-grid Ramsey numbers

A mathematical repository for collaborative research on forward L-grid Ramsey numbers. The complete proof, construction, and limited certificate of the current paper are at [manuscript/main.tex](manuscript/main.tex), references are saved separately in [references.bib](manuscript/references.bib)。

Read First [Index of Propositions and Proofs](docs/RESULTS_INDEX.md), [Open issues and failure routes](docs/OPEN_PROBLEMS.md)and [collaboration agreement](docs/CONTRIBUTING.md)。

Dedicated research workflows see [directed L research skill](.agents/skills/directed-l-grid-research/SKILL.md): Contains three-color upper and lower bound parallel routes, identification and acceptance of new methods, the latest blocking counterexamples in research branches, and complete literature coloring benchmarks that can be directly verified. For the reading and checking scope when creating, see [Organization report](docs/RESEARCH_SKILL_REVIEW.md)。

## question

Forward L is$`(x,y),(x+d,y),(x+d,y+d)`$,in$`d>0`$。
$`R_k(\mathcal L)`$is to make each$`k`$color$`[n]^2`$Coloring has a minimum of monochrome L$`n`$。
for a finite set of integers$`A`$, the strict source is$`V(A)=\{(v,u):u<v,\ u,v\in A\}`$。
The core original documents for this verification are given$`21\le R_3(\mathcal L)\le493`$. For the document version, proof location and scope of application, see [Academic results have been](literature/KNOWN_RESULTS.md). This is a verified baseline and no claim is made that all subsequent work has been exhausted.

## Current mathematical results of this project

The following summary does not omit the assumptions of each theorem in the text. Please refer to the original theorem and proof when citing.

- Accurate counting:$`T=\sum_{d>0}\binom{r_d}{2}`$，$`E=2n^2-n+4T`$；$`T\le CM`$contains$`M\le(2C+1)L`$。
- Joint collision count of two disjoint Golomb classes:$`T\le\min(2M,M+5\rho)`$, and explicit loss and fiber moment estimation for class size imbalance. The local fiber world cannot be directly regarded as the overall source world.
- Any strict source that can be normally dichromated does not contain a complete injective five-dimensional cube; a complete 120-block coloring of a separated four-dimensional cube reaches dimension four.
- The injective three-dimensional cube has at least nine mixed corners; the equal sign is obtained under 2-dissociation.
- Forced graph identity composed of physical source lattice:$`2T=M+2|E(\Gamma)|-\sum_d s_d^2`$。
- The extreme value of a six-label dichromatable stringent source is$`T=16,E=130`$;All equal sign types are$`\{0,1,2,3,4,6\}`$translation, positive integer scaling and reflection.
- Non-aridial$`n\ge3`$Tag set:$`T\le\binom{n}{3}-(n-2)`$, the corresponding energy loss is$`4(n-2)`$。
- The energy bounds of the complete arithmetic product, the complete direct sum, and the paired translation are respectively$`9n^2-15n`$、$`(27n^2-25n)/2`$、$`22n^2-41n`$, must satisfy the completeness, separation or disjoint and dyeability conditions of their respective theorems.
- Double distance representation is given$`T\le6M,M\le13L`$; When each midpoint has at most three long point pairs, it is$`T\le2M,M\le5L`$, coefficient two is asymptotically optimal.
- Image encoding$`A_G=\{5^i+5^j:ij\in E(G)\}`$satisfy$`T(A_G)=2C_4(G)`$, four rings allow chords; the complete family of graphs forces a universal coefficient of at least two.
- High-energy construction of five-dimensional cubes without injectivity satisfies$`E\ge\tfrac12n^{73/26}`$. This construct was not claimed to have normal source II staining.
- The conditional bound under S21 is$`R_3\le379,R_4\le98777`$; Existence type G9 with appropriate span range can be introduced$`R_3\le361`$. These are not unqualified improvements that have been proven.

## Research goal: R3 first, then R4

The long-term main line is to simultaneously raise the lower bound on R3(L), ​​lower its upper bound, and ultimately determine the exact value with matching construction and impossibility proofs. After completing R3(L), ​​start the system research of R4(L). The existing R4 conditional corollary remains as background and is not used as the current main task.

In the short term, we first check the literature benchmarks, reproduce representative certificates, find out the specific obstacles that prevent local estimation from global splicing, and then propose structural lemmas that can explain the compatibility of shared perfective lattices. Each round of work should deliver a complete proof or clear counterexample, not just a larger search size.

Original approach is the core goal. There are diagonal, interval, and Golomb methods as benchmarks; SAT, enumeration, and Lean for discovery, refutation, and verification. Merely adjusting the parameters of the old method or expanding the brute force search does not alone serve as the completion standard for the original mechanism.

For detailed staging, upper and lower bound routes and acceptance criteria, please see [Research Roadmap](docs/ROADMAP.md)。

## Academic achievements and project achievements can be viewed separately

- [Academic achievements and original sources](literature/KNOWN_RESULTS.md): Exact values ​​of two colors, known bounds of three colors, density theorem and related inputs.
- [Literature database](literature/references.bib): Relevant literature entries, including sources of two-color results supplemented in this round.
- [Index of propositions and proofs of this project](docs/RESULTS_INDEX.md): The results and proofs in the paper cannot be used to automatically determine priority.
- [Open Assumptions and Failure Routes](docs/OPEN_PROBLEMS.md): Avoid treating conditional bounds or negated premises as existing upper bounds.

## Recurrence

```sh
cd manuscript
python verify_directed_L_manuscript.py --source main.tex --bib references.bib --output verification_results.json
latexmk -pdf main.tex
```

Python 3.10+, the main verifier only uses the standard library. SAT generation and model checking see`manuscript/SAT_USAGE.md`。
LaTeX requires TeX Live, BibTeX, latexmk and the macro packages used in the text. Lean construction ideas`formal/README.md`。

Table of contents:`manuscript/`Current certifications and certificates;`formal/`Formal source code and historical coverage records;`exploration/`Historical exploration, counterexamples, and failed routes;`docs/`Collaboration and status notes.

Personal information, cover page, acknowledgments, supporting disclosures, and defense materials from the complete paper are not imported. Preserving mathematical source attribution does not amount to claiming that all results are new. This repository does not grant copyright licenses to third-party documents.
