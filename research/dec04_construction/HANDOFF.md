# Exact ceiling for one-dimensional modular constructions

**Finite-checked theorem.** Among all three-colorings of the form
C(x,y) = f((ax+by) mod m), with integer 1 <= m <= 50, arbitrary residues a,b,
and arbitrary three-color word f on Z/mZ, the largest proper square has side
**14**. All coordinates start at zero. A constant offset is absorbed into f.
This result rules out this entire family as a source of a proper side-21
square. Unrestricted proper side-20 squares already exist.

**Four-color control.** The included proper side-38 square gives the
unconditional lower bound R4 >= 39. It is an explicit instance of the
classical arithmetic-progression construction. It corrects the weaker lower
endpoint 21 quoted in the working interval. Neither result improves a Ramsey
upper bound.

## Research card and inputs

The archival affine scan at commit 1780509ed6e066a80acdfea3d10382ae0dfcadcc
attempted 26,103 of 42,924 coefficient pairs for m=2..50 at side 21. Its
negative solver responses lacked proof traces. Local71 repair restrictions
are tied to one physical seed. Here the variables are residues of a linear
projection, free of that seed. The discriminator was to find the exact
threshold for the whole historical modulus range and certify both endpoints.
The scope ends at one projection and modulus 50. With sufficiently large
modulus even an injective encoding of every cell of a finite square is
possible (take a=n, b=1, m=n*n). An unrestricted bound cannot follow.

## Proof of the three-color ceiling

Restrict a hypothetical larger proper square to its lower-coordinate
15-by-15 subsquare. For each choice of m,a,b, identify all cells with the same
residue. Every physical L induces a constraint on one, two or three residues
forbidding a monochromatic assignment on them. Conversely, a word satisfying
all these constraints colors the complete square properly.

Put g=gcd(m,a,b). Dividing all three integers by g gives the same equality
partition, since the projection uses only multiples of g. If q=m/g < 15
the physical L from (0,0) of step q has just one image residue. Otherwise
multiplication of both coefficients by a unit permutes the residues.
Swapping the coefficients also preserves feasibility: the map
(x,y) -> (14-y,14-x) reverses the three cells of every directed L, and sends
the label ax+by to 14(a+b)-(bx+ay). The latter is a permutation of the
swapped labels. These statements concern a whole-family equivalence; an
ordinary transpose of a particular square need not preserve properness.

The trace file contains 945 representatives. The verifier starts independently
from all 42,925 coefficient triples for m=1..50. Exactly 3,973 reduce to
period below 15. Every other triple reduces to a supplied representative.

For each representative the decompressed record is m,a,b (one byte each),
a four-byte big-endian length, then preorder vertex indices. At an index v,
enumerate ascending colors on v. An assigned color is inadmissible exactly
when some induced physical constraint through v has all its remaining
vertices already assigned that color. This includes induced edges with two
vertices. Renumber colors by first appearance: among unused colors try one,
since all unused colors may be permuted while fixing the partial word. A
node with no admissible color closes its branch. Reading one child for each
admissible color covers every solution. The verifier rejects reused branch
indices, truncated or extra subtrees, and missing parameter classes. Every
one of the 5,951,616 nodes closed by this rule or complete child coverage.
The verifier reconstructs the geometry at the bend and calculates forbidden
colors at each node directly. The generator instead maintains incremental
restriction counts on incident triples, using a different geometry loop.
A separate full-square checker found zero violations in all 819 literal Ls of
the side-14 witness, with m=26, a=1 and b=3.

## Four-color construction

A directed L maps under t=x+y to t,t+d,t+2d. Use the classical four-color
length-75 progression-free word on t=0..74. For a nonzero residue r=t mod 37,
write r=2^j mod 37 and take color j mod 4. At t=0,37,74 assign colors 0,1,2,
respectively. The generated 38-square uses this word on each anti-diagonal.
The repository's independent checker inspected all 1,444 cells and 17,575
literal Ls, finding zero monochromatic ones. This direct verification is
sufficient even without the literature input. The historical source describes
the length-75 certificate in section 4.2 and Table 2.
[Herwig, Heule, van Lambalgen and van Maaren](https://www.cs.utexas.edu/~marijn/publications/waerden.pdf).

## Reproduction and restart

From this directory, Java 17+, Node.js and Python 3.10+ suffice.

~~~sh
java Certify.java regenerated.gz
node verify.cjs regenerated.gz
python witnesses.py
python check_witnesses.py
~~~

The generator reconstructs the complete compressed trace from source; its
5,958,231 uncompressed bytes include a 7-byte header for each representative.
The repository checker used for the two included receipts is available at [1780509e](https://github.com/Zetttt-8848/L-free-Grid-Coloring-Problem-Ramsey-Grid-Number/blob/1780509ed6e066a80acdfea3d10382ae0dfcadcc/.agents/skills/directed-l-grid-research/scripts/check_coloring.py).
The uncompressed trace digest is in replay.json. Verify it after
regeneration since gzip encoders can differ. The two positive receipts
identify both input and checker by SHA-256.

For a distinct side-21 family, break residue equalities along a chosen
second linear functional. First test a bounded number of split residue
classes on a selected side-15 obstruction. Keep all lifted physical triples
incident to a split vertex. A positive side-15 witness in the enlarged
family tests its expressive gain; an unconditional new lower endpoint would
require a positive side-21 witness. There is no need to rerun the former
side-21 affine SAT census.

## Coverage

The assignment was read in full. The pinned project instructions, research
skills, Dec 2 root handoff, the row/diagonal reviews, the Kimi round-4
six-cell fixed-support proof, the historical affine scan statement, and the
Dec 2 source files lower/independent.cpp, construct/proper.cpp, and
diagonal/hybrid/check_trace.cpp were reviewed. Those source files implement,
respectively, row-word domains followed by physical propagation, a
first-change decomposition of seed Hamming balls, and a physical quotient
proof replay with independently reconstructed forbidden assignments. The
Kimi contradiction is specific to its four selected constraints. The
side-21 Hamming, row-orbit and diagonal ledgers were consulted for scope.
Their historical large search runs were not re-executed here. Other
historical construction files were inventoried or searched only. No
literature-wide priority claim or formalization is made.
