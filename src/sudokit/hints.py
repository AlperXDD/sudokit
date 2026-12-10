"""Human-style hints: find the next cell a person could fill in, and say why."""

from __future__ import annotations

from dataclasses import dataclass

from .grid import DIGITS, UNITS, GridError, conflicts, peers

_UNIT_KINDS = ("row",) * 9 + ("column",) * 9 + ("box",) * 9


def _unit_name(u: int) -> str:
    return f"{_UNIT_KINDS[u]} {u % 9 + 1}"


def cell_name(index: int) -> str:
    return f"r{index // 9 + 1}c{index % 9 + 1}"


@dataclass(frozen=True)
class Hint:
    index: int
    digit: int
    technique: str  # "hidden single" | "naked single"
    reason: str

    def __str__(self) -> str:
        return f"{cell_name(self.index)} = {self.digit}  ({self.technique}: {self.reason})"


def candidates(grid: list[int]) -> list[frozenset[int]]:
    """Digits not yet used by any peer; filled cells get an empty set."""
    return [frozenset() if grid[i] else DIGITS - {grid[p] for p in peers(i)} for i in range(81)]


def next_hint(grid: list[int]) -> Hint | None:
    """The easiest next step, or None when singles are not enough.

    Order mirrors how people scan a grid: a digit with one place left in a box, then a cell
    with one candidate left, then a digit with one place left in a row or column."""
    if conflicts(grid):
        raise GridError("the grid already breaks a rule; use `check` to see where")
    cands = candidates(grid)
    for i in range(81):
        if not grid[i] and not cands[i]:
            raise GridError(f"{cell_name(i)} has no possible digit; an earlier entry is wrong")

    def hidden(unit_ids: range) -> Hint | None:
        for u in unit_ids:
            unit = UNITS[u]
            for d in sorted(DIGITS - {grid[i] for i in unit}):
                places = [i for i in unit if d in cands[i]]
                if len(places) == 1:
                    return Hint(places[0], d, "hidden single", f"the only place for {d} in {_unit_name(u)}")
        return None

    boxes = hidden(range(18, 27))
    if boxes:
        return boxes
    for i in range(81):
        if len(cands[i]) == 1:
            (d,) = cands[i]
            return Hint(i, d, "naked single", f"{d} is the only digit its row, column and box allow")
    return hidden(range(0, 18))


def solve_with_singles(grid: list[int]) -> tuple[list[Hint], list[int]]:
    """Apply hints until the grid is full or stuck. Returns the steps and the resulting grid."""
    work = list(grid)
    steps: list[Hint] = []
    while 0 in work:
        hint = next_hint(work)
        if hint is None:
            break
        work[hint.index] = hint.digit
        steps.append(hint)
    return steps, work
