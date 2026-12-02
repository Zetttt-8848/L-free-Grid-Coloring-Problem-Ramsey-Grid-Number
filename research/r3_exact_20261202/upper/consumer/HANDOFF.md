# S137 upper-bound checkpoint

**Interval 21 <= R3(L) <= 138. Side 137 UNDECIDED.** Base: codex/research-handoff-20261202 at 5226efedc4ef78a7c383b042611d7987a669dd90; numerical package from codex/swarm-r3-r4-20261126 at 3679a030cb3858168945efd9d5b4569ebe37cb35.

## Fixed consumer on the new square

This is a literal integer transplant of the saved side-138 coefficients. Its gap differs from the historical, numerically optimized 1.049678 working-set diagnostic at 137. For each lower rule retain a canonical translation, move it inward by one coordinate if its coordinate sum would violate the new limit, coalesce resulting duplicates, and generate its actual anti-diagonal partner in the new host. Compute placement-specific floors again. Shorten each inherited unit-step upper triangle by one. The certified score is the sum over physical directed Ls of their nonnegative load times their rainbow indicator. The side-138 control reproduced J=999,999,932,278 and V=998,339,965,644. Side 137 with 3,108 rules (120,734 placements counted with multiplicity) gives J=979,535,174,654 and V=1,569,997,232,961. The largest initial residual load 192,968,491 is on step 26 at (81,55) and (55,29). By lower score the three largest (order,dilation) pairs are (12,1), (14,9) and (13,11). See transfer137.json.

Direct application of hypothetical floors r14>=17 and r15>=17 to existing rules increases J by 9,274,565,932 and 3,074,220 respectively. These are one-pass fixed-coefficient sensitivities. Propagation, stronger directional rays or optimization could change them. Both hypotheses remain open.

The new geometry result that at least four rainbows lie outside the saved T14 support has no direct lift through the cardinality component of these 480 order-14 rules. In every rule the 15 cheapest corners with deterministic tie-breaking already place at least 13 outside *every* one of the six coordinate images simultaneously. These indicator vectors are witnesses for the cardinality relaxation only; coexistence with other ray constraints could matter. See support_gain.json and joint_support.json.

## Exact second-stage improvement

For any embedded proper unit-step T_m the inherited ceiling u(m) = binom(m,2) - (m-1) + floor((m-1)/3) holds for its rainbow count. Subtracting a nonnegative integer price times its corner incidence from the load, paying the price times u(m), gives an upper bound by summing all positive residuals. Use this also for the host main triangle to implement its top-k bound. Coordinate price changes (caps137.json) reduce V to 1,566,139,827,268; cap optimization is heuristic, final inequality is integer-checked.

Each positive-residual L of weight z has three physical pairs: horizontal, vertical, positive-slope diagonal. Under properness, it is either rainbow, with zero equal pairs, or bichromatic, with exactly one. For any t distinct cells on one line, at least b(t)=3q(q-1)/2+rq pairs are equal, where t=3q+r, 0<=r<3, by convexity of sum binom(n_color,2). Charge c*b(t) to such a clique when EVERY pair completes to a physical directed L inside the square. On one line/pair the sum of c over cliques containing the pair must be <= its residual z. Bounds for the three line families can be added because the three pair-equality indicators of a proper physical L sum to at most one. Negative residuals are discarded before charging. This yields 8,099 integer clique coupons across three families. Savings by axis are 92,830,591,851; 92,826,777,583; 95,518,806,407. Verified V=1,284,963,651,427 and margin J-V=-305,428,476,773.

## What a more expensive exact line search can achieve

To cap the best possible saving in this restricted mechanism, choose an explicit assignment of labels {0,1,2} separately for every line, minimize equal-pair cost heuristically, and retain the resulting words (line_words.jsonl.gz). Completeness of this minimization is unnecessary: any assignment upper bounds the true minimum on that line. Summing all 543 attained values gives 312,613,430,974, independently recounted at all steps. The 8,099 clique coupons already certify 281,176,175,841. Even an exact minimum from every independent line would leave a deficit of **at least 273,991,221,640** at these prices. The line words may disagree at shared cells. They establish a limitation of this fixed separate-line relaxation, never a global grid witness.

## Replay

From this directory in a clean pinned checkout with Python 3.12 and NumPy. Use one CPU, 900 MiB and 300 s per transfer, 180 s for all other commands individually. Temporary load files may be deleted after replay. Saved JSON can be checked against new stdout.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python transfer.py --side 138 > /tmp/transfer138.json
python transfer.py --side 137 --dump /tmp/r3-consumer137.npy > /tmp/transfer137.json
cmp /tmp/transfer138.json transfer138_control.json
cmp /tmp/transfer137.json transfer137.json
python caps.py /tmp/r3-consumer137.npy --extra --sweeps 4 > /tmp/caps137.json
cmp /tmp/caps137.json caps137.json
python check_lines.py /tmp/r3-consumer137.npy
python check_limit.py /tmp/r3-consumer137.npy
python support_gain.py
python joint_support.py
```

lines.py and line_limit.py optionally regenerate their compressed witnesses; the checkers use the saved witnesses directly and do not require discovery. check_lines.py and check_limit.py use ordinary Python with assertions enabled. All input paths refer to the pinned worktree. SHA256SUMS covers local deliverables.


## Final checkpoint. Reprice the lower coefficients

Group five tiers by source order and dilation. Their initial upper score residuals and the saved clique constraints can be reused under a changed lower price. For each physical L let u,v,w be the coupon incidence weights for its horizontal, vertical and diagonal equal pairs. Let D be the sum of certified coupon savings and C the paid cap cost. The sound ceiling is C - D + sum max(residual,u,v,w). In a proper coloring exactly one of these four outcomes occurs. This formula continues to hold for signed residuals without requiring any reduction of a coupon. The original ceiling is reproduced exactly. group_array also checks the reflected corner map by two constructions on every priced tier.

Scan each of the top five lower score tiers at multipliers t/16, 0<=t<=32, and run two sweeps. The final factors for (12,1),(14,9),(13,11),(13,5),(13,1) are (17,16,16,17,19)/16. This gives J = 16,014,587,347,476 / 16; V = 20,720,946,277,072 / 16; final deficit **294,147,433,099.75**. This is a further improvement of 11,281,043,673.25 for the explicit score inequality at side 137. It is an exact finite numerical test with an integer certificate after scaling by 16. It makes no claim of optimal pricing. The previous independent-line ceiling uses the *previous* prices and does not prove a lower limit on the new deficit. Default groups.py was replayed with byte-identical JSON under a 45 CPU-second limit.

## Restart

The next bounded price family adds the next five original lower-score tiers while keeping the preceding solution as the starting point. Run in this directory after regenerating the load tensor as above:

```sh
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python groups.py /tmp/r3-consumer137.npy > /tmp/groups-replay.json
cmp /tmp/groups-replay.json groups137.json
(ulimit -t 45; python groups.py /tmp/r3-consumer137.npy --tiers 10 --start groups137.json > /tmp/groups10.json)
```

The ten-tier continuation has not run. If it produces little gain, the next candidate is to rebuild *shifted lower placement classes* to avoid the largest positive residuals at step 26 or add shared-cell couplings across distinct lines. Local complement constraints can also be made into newly oriented columns. A positive absolute margin with all lower/upper certificates checked remains the requirement to change the endpoint.

## Ten-tier checkpoint

The ten-tier restart above has now run twice with exact matching JSON output. ten137.json gives denominator 16 and margin numerator -4,631,663,495,299. The deficit is 289,478,968,456.1875. The verified interval remains 21 <= R3(L) <= 138. Further independent-line pricing at old fixed weights was capped as described above. To compare another family of physical placements against the ten-tier result, use a fresh output and an explicit coefficient prefix.

    timeout 90 python groups.py /tmp/r3-consumer137.npy --tiers 15 --start ten137.json > /tmp/r3-fifteen.json

Treat a negative or timed-out outcome as a diagnostic. A structurally different next test couples mutually intersecting line assignments, subject to explicit shared-cell accounting.
