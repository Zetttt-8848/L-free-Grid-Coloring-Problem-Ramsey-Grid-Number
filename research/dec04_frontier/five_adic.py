"""Evaluate the minimum fixed-channel loss for the per-group five-period words."""
import itertools
import json
from pathlib import Path
import sys

import numpy as np


def run(price_file):
    data = np.load(price_file)
    channels = np.vstack((data["res"], data["charges"]))
    loss = channels.max(axis=0) - channels
    side = 137
    assert np.issubdtype(loss.dtype, np.integer)
    words = [(0, *t) for t in itertools.product(range(3), repeat=4)]
    words = [w for w in words if max(w.count(c) for c in range(3)) <= 2 and w.index(1) < w.index(2)]
    assert len(words) == 15
    groups = {}
    offsets = [0, 0]
    for d in range(1, side):
        modulus = 1
        while d % (5*modulus) == 0:
            modulus *= 5
        groups.setdefault(modulus, []).append(d)
        offsets.append(offsets[-1]+(side-d)**2)

    totals = {}
    for modulus, steps in groups.items():
        group_count = modulus**2
        best = np.full(group_count, 2**62, np.int64)
        choice = np.full(group_count, -1, np.int64)
        for slope in (1, 2, 3):
            # Within each group the word sees only the phase and the step modulo five.
            histogram = np.zeros((group_count, 5, 5, 4), np.int64)
            for d in steps:
                x, y = np.indices((side-d, side-d)).reshape(2,-1)
                group = (x%modulus)*modulus + y%modulus
                phase = (x//modulus + slope*(y//modulus))%5
                index = offsets[d] + x*(side-d) + y
                for channel in range(4):
                    np.add.at(histogram[:,d//modulus%5,:,channel],(group,phase),loss[channel,index])
            scores = np.zeros((group_count, len(words)), np.int64)
            for i, word in enumerate(words):
                for step in range(1, 5):
                    for phase in range(5):
                        a, b, c = (word[(phase+offset*step)%5] for offset in (0, 1, slope+1))
                        assert len({a,b,c})>1
                        channel = int(a==b) + 2*int(b==c) + 3*int(a==c)
                        scores[:,i] += histogram[:,step,phase,channel]
            local = scores.argmin(axis=1)
            values = scores[np.arange(group_count),local]
            improved = values < best
            choice[improved] = (slope-1)*len(words) + local[improved]
            best = np.minimum(best,values)

        # Independently score physical endpoints of the chosen group colorings.
        functions = np.array(words)
        check = 0
        for d in steps:
            x, y = np.indices((side-d, side-d)).reshape(2,-1)
            group = (x%modulus)*modulus+y%modulus
            slope, selected = np.divmod(choice[group], len(words))
            slope += 1
            def color(xx, yy):
                return functions[selected,(xx//modulus+slope*(yy//modulus))%5]
            a, b, c = color(x,y), color(x+d,y), color(x+d,y+d)
            assert not np.any((a==b)&(a==c))
            channel = np.where(a==b,1,np.where(b==c,2,np.where(c==a,3,0)))
            index = offsets[d]+x*(side-d)+y
            check += int(loss[channel,index].sum())
        assert check == best.sum()
        totals[modulus] = check
    return dict(groups=totals,total=sum(totals.values()),needed=1699821800418)


if __name__ == "__main__":
    print(json.dumps(run(Path(sys.argv[1])),indent=2))
