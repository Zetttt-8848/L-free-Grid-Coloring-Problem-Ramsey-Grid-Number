"""Independent finite construction check using row propagation on all random boundaries."""
import itertools
from collections import Counter

# In corner coordinates a right angle and its two arms point up/right.
# Random antidiagonal boundary; recurse from it with h(i,j)=-h(i+1,j)-h(i,j+1).
# Test all 3^7 draws for the 4-square, including simultaneous steps 1 and 3.
n = 4
cells = list(itertools.product(range(n), repeat=2))
pairs = list(itertools.combinations(cells, 2))
joint = {p: Counter() for p in pairs}
tested = 0
for boundary in itertools.product(range(3), repeat=2*n-1):
    field = {(i, 2*n-2-i): color for i, color in enumerate(boundary)}
    for t in range(2*n-3, -1, -1):
        for i in range(t+1):
            j = t-i
            field[i,j] = (-field[i+1,j]-field[i,j+1]) % 3
    # A random homogeneous antidiagonal boundary imposes a common total degree
    # representation, using X,Y with X+Y=-1.
    color = {(i,j): (field[i,j] + (-1)**(i+j)) % 3 for i,j in cells}
    for d in (1, 3):
        for i,j in itertools.product(range(n-d), repeat=2):
            assert len({color[i,j],color[i+d,j],color[i,j+d]}) == 2
    for p in pairs:
        a,b = p
        joint[p][color[a],color[b]] += 1
    tested += 1
assert all(len(v) == 9 and set(v.values()) == {tested//9} for v in joint.values())
print(f'{tested} draws; {len(pairs)} pairs; all 9 ordered labels occur {tested//9} times per pair')
print('All ten directed triples of steps 1 and 3 bichromatic on every draw')
