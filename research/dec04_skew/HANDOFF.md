# All six patch orientations on square hosts

For every square side, every integer triangle dilation, and every physical
placement of T11, T12 or T13, the four skew affine permutations of the
triangle vertices add no cardinality constraint to the 39 archived certified
empty patches beyond the two straight face orientations and the archived
seven-step clearance rule. Every skew placement of a side-16,17,18 profile
square for T13 already has a straight floor >=13, above the catalog cutoff
12. Thus these skew maps cannot change any weighted consumer through this
specific catalog. This result is uniform over future square sides and prices.

Proof. Refer to the input catalog in the November 26 certificate, SHA-256
46489be57d00b0bcbb1da8f73e9dad317ad70ebd1a12e057ffe490f3e8ea5598.
The geometry is a finite comparison of rectangles. The source at the
origin has vertices (0,0),(w,0),(w,w), w=(m-2)d. Any permutation of those
three vertices extends affinely and sends the three sites of any directed
L to a translated directed L of the same step: subtract the common
translation and permute the vertices of the defining triangle. The image
of a catalog square is a parallelogram. It fits inside an axis-aligned
square exactly when its bounding rectangle fits. Introduce the four
integer margins between the sides of the bounding rectangle and the bounding
box of the source triangle. Enclosing rectangles are ordered by these
four margins, coordinatewise.

If d is odd, only stride-one patches apply, so all patch margins are
multiples of d. If d is even, strides one and two apply, with all margins
multiples of d/2. Divide by the respective unit and round down the four
available margins of a host square. Every patch-containment comparison
is preserved, and the only normalized triangle dilations are now 1 and 2.
The two opposite horizontal margins originally have the same sum as the
two vertical margins. Rounding down their scaled values makes the integer
sums differ by at most one. For each skew footprint let delta be its
normalized outer width minus its height. In any available containing
rectangle satisfying that imbalance condition, the shorter axis must
gain at least max(abs(delta)-1,0) units. Distributing exactly that amount
between its two ends gives a finite cover of minimal enlargements. Each
real host contains at least one of these enlargements. It suffices to
exhibit a straight footprint at least as strong in each enlargement.
The seven-step clearance footprints used for this comparison add 7d at
both lower margins, or at both upper margins. An unconditional source
floor also counts if it already suffices. For a profile footprint the
required comparison floor is 13.

Two enumerations check all those containments. The first permutes three
barycentric coordinates at four square vertices; the second derives the
affine map from ordered vertex images and visits every square cell. All
7,588 enlarged empty-patch cases and 21,408 enlarged profile cases pass.
Some smaller enclosing rectangles without the square imbalance condition
fail direct domination, so the domain of the assertion matters. Independently,
at side 137 a direct origin mask compares all 231,398 physical placements
across these three orders and all positive fitting dilations. No floor
increases and no eligible order-13 placement admits a new profile square.
101,594 placements with multiplicity in the active restricted-order
consumer were checked also.

Reproduction: from this directory run both commands, giving the root of
a checkout of the pinned 1780509ed6e066a80acdfea3d10382ae0dfcadcc tree.

    python patch.py PATH_TO_PINNED_ROOT
    python check_containment.py PATH_TO_PINNED_ROOT

The first needs NumPy and the archived transfer module. The second needs
only Python 3 and the pinned certificate. Expected outputs are patches.json
and 'Covered minimal footprints: 7588 21408'. The status is PROVED by
the stated finite geometry check conditional only on the specified list
of input footprints; interpreting their floor labels inherits published
upstream patch proofs. The tests add no upper bound. A new anisotropic
rectangle catalog can escape this comparison; first screen a proposed
footprint against these containment masks before producing an UNSAT proof.

Standalone all-side theorem replay from main: run python check_containment.py
with no arguments. patch_inputs.json is the exact list of 39 records
extracted from the above compressed certificate; supplying the pinned
checkout compares this list entry for entry as well as checking its source
digest. The optional side-137 consumer replay patch.py reads the larger
pinned source checkout.
