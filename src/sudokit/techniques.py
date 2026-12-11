"""A human-style solver: singles, locked candidates and naked pairs, with explanations.

Unlike `solver`, which searches, this only uses deductions a person can follow, so it can tell
how hard a puzzle feels and explain every step, including steps that only remove candidates.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .grid import DIGITS, UNITS, GridError, conflicts, peers
from .hints import _unit_name, cell_name

# from easiest to hardest; the grade of a puzzle is the hardest technique it needs
LADDER = ("naked single", "hidden single", "locked candidates", "naked pair")
GRADES = {
    "naked single": "easy",
    "hidden single": "easy",
    "locked candidates": "medium",
    "naked pair": "hard",
}
_BOXES = range(18, 27)
_LINES = range(0, 18)


@dataclass(frozen=True)
class Step:
    technique: str
    reason: str
    placement: tuple[int, int] | None = None  # (cell, digit)
    eliminations: tuple[tuple[int, int], ...] = ()  # (cell, digit) candidates removed

    def __str__(self) -> str:
        if self.placement:
            cell, digit = self.placement
            return f"{cell_name(cell)} = {digit}  ({self.technique}: {self.reason})"
        removed = ", ".join(f"{d} from {cell_name(c)}" for c, d in self.eliminations)
        return f"remove {removed}  ({self.technique}: {self.reason})"


@dataclass
class Grading:
    grade: str  # easy | medium | hard | expert | unsolvable
    steps: list[Step] = field(default_factory=list)
    grid: list[int] = field(default_factory=list)

    @property
    def counts(self) -> dict[str, int]:
        out: dict[str, int] = {}
        for step in self.steps:
            out[step.technique] = out.get(step.technique, 0) + 1
        return out


class _State:
    def __init__(self, grid: list[int]) -> None:
        if conflicts(grid):
            raise GridError("the grid already breaks a rule; use `check` to see where")
        self.grid = list(grid)
        self.cands = [set() if v else set(DIGITS - {grid[p] for p in peers(i)}) for i, v in enumerate(grid)]
        for i in range(81):
            if not self.grid[i] and not self.cands[i]:
                raise GridError(f"{cell_name(i)} has no possible digit; an earlier entry is wrong")

    def place(self, i: int, d: int) -> None:
        self.grid[i] = d
        self.cands[i].clear()
        for p in peers(i):
            self.cands[p].discard(d)

    def apply(self, step: Step) -> None:
        if step.placement:
            self.place(*step.placement)
        for i, d in step.eliminations:
            self.cands[i].discard(d)

    # -- techniques, each returning the first step found ------------------------------------
    def naked_single(self) -> Step | None:
        for i in range(81):
            if len(self.cands[i]) == 1:
                (d,) = self.cands[i]
                return Step("naked single", f"{d} is the only candidate left", (i, d))
        return None

    def hidden_single(self, units: range | tuple[int, ...] = (*_BOXES, *_LINES)) -> Step | None:
        for u in units:
            for d in sorted(DIGITS - {self.grid[i] for i in UNITS[u]}):
                places = [i for i in UNITS[u] if d in self.cands[i]]
                if len(places) == 1:
                    return Step("hidden single", f"the only place for {d} in {_unit_name(u)}", (places[0], d))
        return None

    def locked_candidates(self) -> Step | None:
        # pointing: a digit confined to one line inside a box leaves the rest of that line;
        # claiming: a digit confined to one box inside a line leaves the rest of that box
        for inner_ids, outer_ids, verb in ((_BOXES, _LINES, "pointing"), (_LINES, _BOXES, "claiming")):
            for u in inner_ids:
                unit = set(UNITS[u])
                for d in range(1, 10):
                    places = {i for i in unit if d in self.cands[i]}
                    if len(places) < 2:
                        continue
                    for v in outer_ids:
                        other = set(UNITS[v])
                        if places <= other:
                            removed = tuple((i, d) for i in sorted(other - unit) if d in self.cands[i])
                            if removed:
                                reason = (
                                    f"{verb}: in {_unit_name(u)}, {d} can only go in {_unit_name(v)}, "
                                    f"so the rest of {_unit_name(v)} can't be {d}"
                                )
                                return Step("locked candidates", reason, eliminations=removed)
        return None

    def naked_pair(self) -> Step | None:
        for u in range(27):
            unit = UNITS[u]
            pairs: dict[frozenset[int], list[int]] = {}
            for i in unit:
                if len(self.cands[i]) == 2:
                    pairs.setdefault(frozenset(self.cands[i]), []).append(i)
            for digits, cells in pairs.items():
                if len(cells) != 2:
                    continue
                removed = tuple(
                    (i, d) for i in unit if i not in cells for d in sorted(digits) if d in self.cands[i]
                )
                if removed:
                    a, b = sorted(digits)
                    names = " and ".join(cell_name(c) for c in cells)
                    reason = f"{names} must hold {a} and {b} between them in {_unit_name(u)}"
                    return Step("naked pair", reason, eliminations=removed)
        return None

    def next_step(self) -> Step | None:
        # same scanning order as `hints.next_hint`: boxes, lone candidates, rows/columns
        for technique in (
            lambda: self.hidden_single(_BOXES),
            self.naked_single,
            lambda: self.hidden_single(_LINES),
            self.locked_candidates,
            self.naked_pair,
        ):
            step = technique()
            if step:
                return step
        return None


def human_solve(grid: list[int], max_steps: int = 2000) -> Grading:
    """Solve with human techniques only and grade the puzzle by the hardest one used.

    `expert` means these techniques get stuck (a harder technique or a guess is needed).

    >>> from sudokit.grid import parse
    >>> puzzle = "53..7....6..195....98....6.8...6...34..8.3..17...2...6.6....28....419..5....8..79"
    >>> g = human_solve(parse(puzzle))
    >>> g.grade, 0 in g.grid
    ('easy', False)
    """
    state = _State(grid)
    steps: list[Step] = []
    while 0 in state.grid and len(steps) < max_steps:
        step = state.next_step()
        if step is None:
            return Grading("expert", steps, state.grid)
        state.apply(step)
        steps.append(step)
    hardest = max((LADDER.index(s.technique) for s in steps), default=0)
    return Grading(GRADES[LADDER[hardest]], steps, state.grid)
