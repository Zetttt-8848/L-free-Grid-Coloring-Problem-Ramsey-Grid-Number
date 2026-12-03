"""Check binary sources, both boundary witnesses, and a compressed RUP proof."""
from collections import defaultdict, deque
from gzip import open as open_gzip
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent


def prove(test, message):
    if not test:
        raise ValueError(message)


def geometry(word):
    cells = [(x, y) for y in range(len(word)) for x in range(y, len(word))]
    for x, y in cells:
        for h in range(1, len(word) - x):
            edge = ((x, y), (x+h, y), (x+h, y+h))
            if sum(word[a] == word[b] for a, b in edge) >= 2:
                yield edge


def verify_sources():
    word, *tables = (HERE / 'sources61.txt').read_text().splitlines()
    prove(len(word) == 61 and set(word) == set('012') and len(tables) == 3, 'bad word')
    for color, bits in enumerate(tables):
        a = [x for x, v in enumerate(word) if int(v) == color]
        pairs = [(x, y) for y, x in combinations(a, 2)]
        prove(set(bits) <= set('01') and len(pairs) == len(bits), 'bad source table')
        vals = dict(zip(pairs, bits))
        corners = 0
        for x, y in pairs:
            for t in range(1, len(word) - x):
                if (x+t, y) in vals and (x+t, y+t) in vals:
                    prove(len({vals[x, y], vals[x+t, y], vals[x+t, y+t]}) == 2, 'binary corner')
                    corners += 1
        print(f'Color {color}: {len(a)} marks, {len(pairs)} cells, {corners} corners')
    return word


def check_boundary(word, filename):
    w, assignment = (HERE / filename).read_text().splitlines()
    prove(w == word and len(w) == 48, 'wrong 48-letter word')
    cells = [(x, y) for y in range(48) for x in range(y, 48)]
    prove(len(cells) == len(assignment) and set(assignment) <= set('012'), 'bad triangle')
    values = dict(zip(cells, assignment))
    for x, y in cells:
        if x == y:
            prove(values[x, y] == w[x], 'bad diagonal')
        elif w[x] == w[y]:
            prove(values[x, y] != w[x], 'bad source')
    edges = list(geometry(w))
    for edge in edges:
        prove(len({values[p] for p in edge}) >= 2, 'monochromatic corner')
    print(f'{filename}: {len(cells)} cells, {len(edges)} corners')


def formula(word):
    cells = [(x, y) for y in range(len(word)) for x in range(y, len(word))]
    first = {p: 1 + 3*i for i, p in enumerate(cells)}
    for x, y in cells:
        a = first[x, y]
        yield [a, a+1, a+2]
        for r, s in combinations(range(3), 2):
            yield [-a-r, -a-s]
        c = int(word[x])
        if x == y:
            yield [a+c]
        elif word[x] == word[y]:
            yield [-a-c]
    for edge in geometry(word):
        for z in range(3):
            yield [-first[p]-z for p in edge]


class Propagator:
    def __init__(self, variables):
        self.watch = defaultdict(list)
        self.units = []
        self.value = [0] * (variables + 1)

    def add(self, clause):
        if len(clause) == 1:
            self.units.append(clause[0])
        elif len(clause) > 1:
            self.watch[clause[0]].append(clause)
            self.watch[clause[1]].append(clause)

    def conflict(self, assumptions):
        queue = deque(self.units)
        queue.extend(assumptions)
        assigned = []
        try:
            while queue:
                literal = queue.popleft()
                variable = abs(literal)
                old = self.value[variable]
                if old:
                    if old != literal:
                        return True
                    continue
                self.value[variable] = literal
                assigned.append(variable)
                false = -literal
                watched = self.watch[false]
                i = 0
                while i < len(watched):
                    clause = watched[i]
                    if clause[0] == false:
                        clause[0], clause[1] = clause[1], false
                    other = clause[0]
                    status = self.value[abs(other)]
                    if status == other:
                        i += 1
                        continue
                    j = 2
                    while j < len(clause) and self.value[abs(clause[j])] == -clause[j]:
                        j += 1
                    if j < len(clause):
                        replacement = clause[j]
                        clause[1], clause[j] = replacement, false
                        self.watch[replacement].append(clause)
                        watched[i] = watched[-1]
                        watched.pop()
                    elif status:
                        return True
                    else:
                        queue.append(other)
                        i += 1
            return False
        finally:
            for var in assigned:
                self.value[var] = 0


def replay(word):
    n = len(word)
    variables = 3*n*(n+1)//2
    checker = Propagator(variables)
    initial = 0
    for clause in formula(word):
        checker.add(clause)
        initial += 1
    empty = False
    with open_gzip(HERE / 'proof49.rup.gz', 'rt', encoding='ascii') as proof:
        for step, line in enumerate(proof, 1):
            row = list(map(int, line.split()))
            prove(not empty and row and row.pop() == 0, 'invalid RUP format')
            prove(all(0 < abs(v) <= variables for v in row), 'variable out of range')
            prove(checker.conflict(-v for v in row), f'invalid RUP addition {step}')
            empty = not row
            checker.add(row)
    prove(empty, 'refutation missing empty clause')
    print(f'49-letter obstruction: {variables} variables, {initial} clauses, {step} RUP additions')


if __name__ == '__main__':
    diagonal = verify_sources()
    check_boundary(diagonal[:48], 'prefix48.txt')
    check_boundary(diagonal[1:49], 'suffix48.txt')
    replay(diagonal[:49])
