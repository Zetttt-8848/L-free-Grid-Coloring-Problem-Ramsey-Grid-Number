"""Verify private-window witnesses, common physical assignments and a RUP refutation."""
from itertools import combinations
from math import gcd
from pathlib import Path

DATA = Path(__file__).resolve().parent


def points_id(marks):
    return {(x, y): i for i, (y, x) in enumerate(combinations(marks, 2), 1)}


def corners(marks, side):
    present = set(marks)
    for u, v in combinations(marks, 2):
        for t in range(1, marks[-1] - v + 1):
            if u + t in present and v + t in present:
                if 1 + (v + t - u) // gcd(v - u, t) <= side:
                    yield (v, u), (v + t, u), (v + t, u + t)


def check_bits(marks, bits, side):
    ids = points_id(marks)
    assert len(bits) == len(ids) and set(bits) <= {'0', '1'}
    total = 0
    for corner in corners(marks, side):
        assert len({bits[ids[cell] - 1] for cell in corner}) == 2
        total += 1
    return total


def normalized(values):
    rel = tuple(p - values[0] for p in values)
    scale = gcd(*rel)
    return tuple(p // scale for p in rel)


def check_windows(word):
    models = {}
    for line in (DATA / 'models.txt').read_text().splitlines():
        key, bits = line.split()
        marks = tuple(map(int, key.split(',')))
        assert marks == tuple(sorted(set(marks))) and marks == normalized(marks)
        assert marks not in models
        models[marks] = bits
        check_bits(marks, bits, 42)
    required = set()
    windows = 0
    for step in range(1, len(word)):
        for i in range(len(word)):
            size = min(42, 1 + (len(word) - i - 1) // step)
            if i >= step and size < 42:
                continue
            if size < 2:
                continue
            windows += 1
            for color in '012':
                marks = [j for j in range(size) if word[i + step*j] == color]
                if len(marks) >= 3:
                    required.add(normalized(marks))
    assert required == set(models)
    return windows, len(required)


def rup(database, candidate):
    # To check a derivation, force all literals of its clause false and run
    # unit propagation to contradiction on the already validated clauses.
    valuation = {-lit for lit in candidate}
    if any(-lit in valuation for lit in valuation):
        return True
    while True:
        before = len(valuation)
        for clause in database:
            if any(lit in valuation for lit in clause):
                continue
            rest = [lit for lit in clause if -lit not in valuation]
            if not rest:
                return True
            if len(rest) == 1:
                valuation.add(rest[0])
        if len(valuation) == before:
            return False


def check_refutation(word, width, stem):
    marks = list(map(int, (DATA / (stem + '.txt')).read_text().split()))
    assert marks == sorted(set(marks)) and all(word[i] == '1' for i in marks)
    if stem == 'local43':
        assert marks[-1] - marks[0] + 1 == 43
    ids = points_id(marks)
    database = [(1,)]  # swap both binary labels if the first one is zero
    for edge in corners(marks, width):
        a = tuple(ids[cell] for cell in edge)
        database.extend([a, tuple(-lit for lit in a)])
    initial = len(database)
    derived = 0
    rows = (DATA / (stem + '.rup')).read_text().splitlines()
    for line_no, row in enumerate(rows):
        if row.startswith('d '):
            continue  # retaining a validated clause preserves soundness
        encoded = list(map(int, row.split()))
        assert encoded.pop() == 0 and all(0 < abs(x) <= len(ids) for x in encoded)
        candidate = tuple(encoded)
        assert candidate or line_no == len(rows) - 1
        assert rup(database, candidate), (line_no + 1, candidate)
        database.append(candidate)
        derived += 1
    assert database[-1] == ()
    return len(marks), len(ids), (initial - 1) // 2, derived


def main():
    word = (DATA / 'word.txt').read_text().strip()
    assert len(word) == 137 and set(word) == set('012')
    print('Maximal arithmetic windows and normalized witnesses:', *check_windows(word))
    word_copy, *tables = (DATA / 'joint20.txt').read_text().splitlines()
    assert word_copy == word and len(tables) == 3
    stats = []
    for c, bits in enumerate(tables):
        marks = [p for p, val in enumerate(word) if val == str(c)]
        stats.append((len(marks), len(bits), check_bits(marks, bits, 20)))
    print('Common models at width 20 (marks, cells, corners):', stats)
    print('Width 21 refutation (marks, cells, corners, RUP additions):', *check_refutation(word, 21, 'core21'))
    print('Single width-43 refutation (marks, cells, corners, RUP additions):', *check_refutation(word, 43, 'local43'))


if __name__ == '__main__':
    main()
