"""Cached bounded heuristic penalties for SAT-proved assumption nogoods.

A core is a nonempty iterable of ``(cell_index, color)`` assignments which
cannot all hold in the SAME base formula.  This module does not prove that
property; the caller must supply only cores returned by a completed UNSAT
assumption solve.  UNKNOWN, timeout, phase suggestions and unsatisfied local
triples are not evidence for an assumption core.

Color labels are literal labels 0, 1 and 2.  No color renaming, coordinate
transformation or generalization is performed.  Dropping a core because of
the capacity cap only weakens this heuristic and never establishes UNSAT.
"""

from __future__ import annotations


class CoreFeedback:
    """Maintain the weighted number of fully matched nogoods incrementally.

    ``colors`` is copied.  Synchronize each external recoloring with
    ``recolor(cell, old, new)`` or use ``reset_colors`` for a new candidate.
    Do not mutate the public state lists directly. ``delta`` reads a cached
    three-color cost table in constant time. Recoloring visits incident cores
    and updates table entries only when a core has zero or one mismatch.

    ``weight`` is the default weight increment for ``add``.  Repeated cores
    receive more weight, up to ``max_weight``.  Once ``max_cores`` is reached,
    new distinct cores are ignored, while old cores can still gain weight.
    The caps bound memory and discourage a repeated core dominating forever.
    """

    def __init__(self, colors, max_cores=256, max_weight=32, weight=1):
        self.colors = self._validated_colors(colors)
        self._nonnegative_integer(max_cores, "max_cores")
        self._positive_integer(max_weight, "max_weight")
        self._positive_integer(weight, "weight")
        self.max_cores = max_cores
        self.max_weight = max_weight
        self.default_weight = weight
        self.cores = []
        self.weights = []
        self.mismatches = []
        self._mismatched = []
        self.incident = [[] for _ in self.colors]
        self.cost = [[0, 0, 0] for _ in self.colors]
        self.bad = []
        self._bad_position = []
        self._index = {}
        self.weighted_violations = 0

    @staticmethod
    def _nonnegative_integer(value, name):
        if type(value) is not int or value < 0:
            raise ValueError(f"{name} must be a nonnegative integer")

    @staticmethod
    def _positive_integer(value, name):
        if type(value) is not int or value < 1:
            raise ValueError(f"{name} must be a positive integer")

    @staticmethod
    def _color(value):
        if type(value) is not int or not 0 <= value < 3:
            raise ValueError("colors must be integer labels 0, 1, or 2")

    @classmethod
    def _validated_colors(cls, colors):
        result = list(colors)
        for color in result:
            cls._color(color)
        return result

    def _cell(self, cell):
        if type(cell) is not int or not 0 <= cell < len(self.colors):
            raise ValueError("cell index is outside the candidate")

    def _canonical(self, core):
        assignments = {}
        for item in core:
            try:
                cell, color = item
            except (TypeError, ValueError) as exc:
                raise ValueError("each core entry must be a (cell, color) pair") from exc
            self._cell(cell)
            self._color(color)
            if cell in assignments and assignments[cell] != color:
                raise ValueError("one core cannot require two colors of one cell")
            assignments[cell] = color
        if not assignments:
            raise ValueError("an empty UNSAT core must be handled outside the heuristic")
        return tuple(sorted(assignments.items()))

    def _add_bad(self, index):
        if self._bad_position[index] < 0:
            self._bad_position[index] = len(self.bad)
            self.bad.append(index)

    def _remove_bad(self, index):
        position = self._bad_position[index]
        if position >= 0:
            last = self.bad.pop()
            if position < len(self.bad):
                self.bad[position] = last
                self._bad_position[last] = position
            self._bad_position[index] = -1

    def _adjust_core_cost(self, index, amount):
        """Adjust conditional assignment costs in the current mismatch state.

        With no mismatches, every member's required color incurs this core's
        weight. With one mismatch, only assigning the mismatched member its
        required color can match the whole core. Two mismatches cannot be
        repaired by any single recoloring and therefore contribute no cost.
        """
        wrong = self._mismatched[index]
        if not wrong:
            for cell, required in self.cores[index]:
                self.cost[cell][required] += amount
        elif len(wrong) == 1:
            cell, required = next(iter(wrong))
            self.cost[cell][required] += amount

    def add(self, core, weight=None):
        """Add/reinforce a proved nogood; return whether the pool changed.

        Duplicate entries of the same assignment collapse.  Different colors
        at one cell and empty cores are rejected.  Labels are never normalized.
        Validation occurs even when the pool has reached its capacity.
        """
        increment = self.default_weight if weight is None else weight
        self._positive_integer(increment, "weight")
        canonical = self._canonical(core)
        index = self._index.get(canonical)
        if index is not None:
            increase = min(self.max_weight - self.weights[index], increment)
            if not increase:
                return False
            self.weights[index] += increase
            self._adjust_core_cost(index, increase)
            if self.mismatches[index] == 0:
                self.weighted_violations += increase
            return True
        if len(self.cores) >= self.max_cores:
            return False
        index = len(self.cores)
        stored_weight = min(increment, self.max_weight)
        wrong = {pair for pair in canonical if self.colors[pair[0]] != pair[1]}
        mismatch = len(wrong)
        self._index[canonical] = index
        self.cores.append(canonical)
        self.weights.append(stored_weight)
        self.mismatches.append(mismatch)
        self._mismatched.append(wrong)
        self._bad_position.append(-1)
        for cell, color in canonical:
            self.incident[cell].append((index, color))
        self._adjust_core_cost(index, stored_weight)
        if mismatch == 0:
            self._add_bad(index)
            self.weighted_violations += stored_weight
        return True

    def delta(self, cell, new):
        """Return weighted objective(new candidate) minus objective(current)."""
        self._cell(cell)
        self._color(new)
        old = self.colors[cell]
        if old == new:
            return 0
        return self.cost[cell][new] - self.cost[cell][old]

    def recolor(self, cell, old, new):
        """Apply one synchronized move; reject a stale ``old`` color."""
        self._cell(cell)
        self._color(old)
        self._color(new)
        if self.colors[cell] != old:
            raise ValueError("old color differs from feedback state; synchronize candidates")
        if old == new:
            return
        for index, required in self.incident[cell]:
            before = self.mismatches[index]
            after = before + (new != required) - (old != required)
            # Moving between two non-required colors changes neither this
            # core's mismatch set nor its contribution to any cost entry.
            if before == after:
                continue
            if before <= 1:
                self._adjust_core_cost(index, -self.weights[index])
            if new == required:
                self._mismatched[index].remove((cell, required))
            else:
                self._mismatched[index].add((cell, required))
            self.mismatches[index] = after
            if after <= 1:
                self._adjust_core_cost(index, self.weights[index])
            if before == 0 and after != 0:
                self.weighted_violations -= self.weights[index]
                self._remove_bad(index)
            elif before != 0 and after == 0:
                self.weighted_violations += self.weights[index]
                self._add_bad(index)
        self.colors[cell] = new

    def reset_colors(self, colors):
        """Synchronize another candidate without discarding learned cores."""
        updated = self._validated_colors(colors)
        if len(updated) != len(self.colors):
            raise ValueError("candidate size differs from feedback state")
        self.colors = updated
        self.bad = []
        self._bad_position = [-1] * len(self.cores)
        self.weighted_violations = 0
        self.cost = [[0, 0, 0] for _ in self.colors]
        for index, core in enumerate(self.cores):
            wrong = {pair for pair in core if updated[pair[0]] != pair[1]}
            mismatch = len(wrong)
            self._mismatched[index] = wrong
            self.mismatches[index] = mismatch
            self._adjust_core_cost(index, self.weights[index])
            if mismatch == 0:
                self._add_bad(index)
                self.weighted_violations += self.weights[index]

    def evaluate(self, colors=None):
        """Recompute the weighted objective from assignments, ignoring caches."""
        candidate = self.colors if colors is None else self._validated_colors(colors)
        if len(candidate) != len(self.colors):
            raise ValueError("candidate size differs from feedback state")
        return sum(weight for core, weight in zip(self.cores, self.weights)
                   if all(candidate[cell] == color for cell, color in core))

    def candidate_moves(self, rng):
        """Moves that escape one uniformly selected currently violated core.

        Empty means no stored core is violated; it is NOT a feasibility claim.
        Each returned move changes a required color and breaks the chosen core.
        """
        if not self.bad:
            return []
        core = self.cores[rng.choice(self.bad)]
        return [(cell, color) for cell, required in core for color in range(3)
                if color != required]

    def check(self):
        """Slow state consistency assertions for QA, not proof of core validity."""
        expected = [sum(self.colors[cell] != color for cell, color in core)
                    for core in self.cores]
        assert self.mismatches == expected, "core mismatch counts differ"
        assert self._mismatched == [
            {pair for pair in core if self.colors[pair[0]] != pair[1]}
            for core in self.cores
        ], "core mismatch assignment sets differ"
        expected_cost = [[0, 0, 0] for _ in self.colors]
        for core, weight in zip(self.cores, self.weights):
            for cell, required in core:
                if all(self.colors[other] == color for other, color in core if other != cell):
                    expected_cost[cell][required] += weight
        assert self.cost == expected_cost, "cached core assignment costs differ"
        violated = {index for index, mismatch in enumerate(expected) if mismatch == 0}
        assert set(self.bad) == violated, "violated core set differs"
        assert len(self.bad) == len(violated), "duplicate violated core index"
        assert self.weighted_violations == self.evaluate(), "core objective differs"
        for index, position in enumerate(self._bad_position):
            if index in violated:
                assert 0 <= position < len(self.bad) and self.bad[position] == index
            else:
                assert position == -1
        assert len(self.cores) <= self.max_cores
        assert all(0 < weight <= self.max_weight for weight in self.weights)
