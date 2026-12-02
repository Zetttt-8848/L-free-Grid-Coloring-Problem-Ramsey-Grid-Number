# Signed-diagonal repair frontier

On a fresh checkout, from the repository root run `python -B research/r3_exact_20261202/diagonal/regenerate.py` first. This regenerates the exact 601 proof traces and verifies the hash of the full uncompressed proof before replay.

Every proper square S21 must break the seed equalities on at least ten distinct lines x-y relative to local71. A line is broken when two cells of the same seed color on it receive different colors. This theorem allows independent arbitrary maps, including maps that identify two different original colors, on every unbroken diagonal. Its application is conditional on the candidate grid being proper; existence is open. The certified global interval remains 21 <= R3(L) <= 138.

## Evidence and reproduction

Start in this directory. discovery.json.xz contains 601 contradiction certificates; 16 four-cliques are visible in the unbroken seed partition. independent.py verifies physical L witnesses, equality propagation, diamond steps, and covering tree. The core family covers every mask of at most eight released diagonals. The full ternary checker excludes the 610 remaining size-nine masks. All smaller masks are included by padding to nine. See hybrid/REVIEW.md and hybrid/verification.json. The first unresolved graph-only example demonstrates why all ternary constraints are needed. The core counterexample-free range and first-open experiment are in REVIEW.md and first_open/.

    python -B -O independent.py discovery.json.xz > /tmp/r3-core-review.json
    cmp independent_results.json /tmp/r3-core-review.json
    (cd hybrid && python -B -O verify_batch.py)

To resume the discovery program from archived bytes, decompress discovery.json.xz to discovery.json in a private worktree. The pure implication search stopped at the first open nine-line mask. For a future ten-line test enumerate size-ten transversals with hybrid/masks.py:enumerate_masks(cores,10,limit); use a new output directory and small shards. Keep nine-mask files pinned. The first useful positive object is a proper coloring, while a complete negative result would improve only a seed-relative structural requirement. Finite structural depth, row distance and Hamming distance count different resources and are not added together.
