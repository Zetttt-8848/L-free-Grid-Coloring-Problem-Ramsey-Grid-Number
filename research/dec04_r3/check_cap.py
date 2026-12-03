"""Replay the cap obstruction directly from two pinned exact JSON files."""
from pathlib import Path
import hashlib
import json
import sys

src = Path(sys.argv[1])
def read(name, digest):
    data = (src / name).read_bytes().replace(b'\r\n', b'\n')
    assert hashlib.sha256(data).hexdigest() == digest
    return json.loads(data)

cap = read('caps137.json', '19c65371780abac2614a5ef300e7bab1bf4f4d07afa1f03a336dd80bb2455619')
tiers = read('ten137.json', 'c07d8a9da61f22f816d5767c759edc3ec32a2694d38155e541b5c209b79ef88f')
n = cap['side']
paid = 0
by_order = {}
for x, y, m, price in cap['prices']:
    length = 1 + n - m
    # A translated triangle spans m-2 cells in each direction.
    assert 0 <= x and 0 <= y and x + y <= length
    orbit = {(x, y), (length-y, length-x)}
    # In a proper strict m-triangle each equal pair belongs to one L.
    # Balanced ternary counts minimize equal pairs on each line.
    equal_min = 0
    for size in range(1, m):
        q, r = divmod(size, 3)
        equal_min += 3 * q * (q-1)//2 + r*q
    ceiling = m*(m-1)*(m-2)//6 - 3*equal_min
    assert ceiling == m*(m-1)//2 - (m-1) + (m-1)//3
    paid += price * len(orbit) * ceiling
    by_order[m] = by_order.get(m, 0) + len(orbit)
print(json.dumps(dict(side=n, cap_cost=paid, cap_placements=sum(by_order.values()),
                      expected_original_equality_cost=cap['V']-paid,
                      original_deficit_lower_bound=paid-cap['J'],
                      ten_tier_deficit_numerator=tiers['denominator']*paid-tiers['final_J_numerator'],
                      ten_tier_denominator=tiers['denominator']), indent=2))
