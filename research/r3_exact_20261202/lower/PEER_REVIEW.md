# Cross-track review of geometry and defect mobility

Reviewed by the lower-row-pattern implementer, independently of the authors of these two tracks, on the December 2 pinned checkout. Review target hashes are printed below. This was a code and quantifier review. The large triangle enumerations were not rerun by this reviewer.

## Fixed support on T14

In ../upper/geometry/offseed.cpp the ordered cell id x(x-1)/2+y places both other cells before the final vertex (x+d,y+d); each physical triple is listed once. At that last vertex the DFS rejects three equal colors and charges pairwise-distinct triples exactly when the input bit is absent. Both prune conditions are monotone. Trial colors through the largest existing color plus one, capped at 2, exhaust first-occurrence canonical palettes. In ../upper/geometry/replay.cpp the opposite y ordering ensures that both the earlier-row start and later-y endpoint are assigned upon reaching the bend. The horizontal and vertical bitsets align at bit d exactly when their cells lie at displacement d from that bend. Their intersection detects monochromaticity and the two crossed intersections detect rainbow cells. Budget 2 and 3 completed with zero leaves in both independent orderings. The recorded four-budget runs hit their limits, which by themselves imply nothing for that budget. The off-support theorem is about one fixed set of 16 positions in one orientation; its global use would need a valid placement count with overlap protection.

## Side-21 defect mobility

In ../construct/mobility.py the DFS tests every literal positive-step L in x-major coordinates. For a target which cures the initial defect and has at most one final defect, if the chosen bad triple will cease being bad, at least one as-yet-uncommitted vertex needs to change, and both alternative colors are considered. If it remains bad, it must be the unique allowed target defect and the reserve branch suffices. Reserving the old defect is unnecessary because the stated target requires it to disappear. When commitments are exhausted, the current vector is the only represented coloring; if the only current defect is the reserved new one the success check has already accepted. Incremental updates recompute all affected triples for each trial color and on restoration. The conclusion is relative to the one initial matrix, physical defect location, and completely tested radii only; a different one-defect matrix is a search seed. This reviewer did not infer full-square impossibility or unbounded rigidity.

## Input hashes
fc2b7cd1466d07a431c50dd81796a8a8a4e0c32c2593601f3b4334e5d8150ee5  ../construct/mobility.py
62b9a718c451c850229df068446d4f9da23aca2c1cbc555bab32e3c2f200f4af  ../upper/geometry/offseed.cpp
2f4022734b4fc8093efd3f69485c340c86d2d20311777f7fc168a5f339caee49  ../upper/geometry/replay.cpp
0a05f67c4b70a9b7d7dd1242becd8982cbf5c7d6f7ae6a27050d69a49037eadf  ../upper/geometry/seed.txt
eb99d80da62f9bd49de33e14e56690efba15cc98f3d8230d2621636b34ad64df  ../upper/geometry/offseed2.json
07469622eee6adb297635d41f97f7833d65ca4e3ffb6083d47785a33a6c57fe3  ../upper/geometry/offseed3.json
b65c5d554723b928c70e9471e26d60b8c2e57090176a8832a27f20326abaa4aa  ../upper/geometry/offseed4.json
a5d92d2ce62387c7dec570113e4f167bdb15201a3703c0c319e46de0db4d0f59  ../upper/geometry/replay2.json
0d9b71a556ce6202775a10cd55c5faa5a9397dee5233c86e37fb9474bf94e1ed  ../upper/geometry/replay3.json
925d25d69026067f60610837d2f500cc0d731012bbc1b079df4488692a091f47  ../upper/geometry/replay4.json
