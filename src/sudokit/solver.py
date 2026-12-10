"""Constraint propagation + depth-first search over candidate sets."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass

from .grid import DIGITS, UNITS, conflicts, peers

Candidates = list[set[int]]


@dataclass
class Stats:
    guesses: int = 0
    propagations: int = 0


def _assign(cands: Candidates, i: int, d: int, stats: Stats) -> bool:
    for other in cands[i] - {d}:
        if not _eliminate(cands, i, other, stats):
            return False
    return True


def _eliminate(cands: Candidates, i: int, d: int, stats: Stats) -> bool:
    if d not in cands[i]:
        return True
    cands[i].discard(d)
    stats.propagations += 1
    if not cands[i]:
        return False
    # naked single: one candidate left -> remove it from peers
    if len(cands[i]) == 1:
        (last,) = cands[i]
        if not all(_eliminate(cands, p, last, stats) for p in peers(i)):
            return False
    # hidden single: a unit has only one place left for d
    for unit in UNITS:
        if i not in unit:
            continue
        places = [j for j in unit if d in cands[j]]
        if not places:
            return False
        if len(places) == 1 and len(cands[places[0]]) > 1:
            if not _assign(cands, places[0], d, stats):
                return False
    return True


def _initial(grid: list[int], stats: Stats) -> Candidates | None:
    if conflicts(grid):
        return None
    cands: Candidates = [set(DIGITS) for _ in range(81)]
    for i, v in enumerate(grid):
        if v and not _assign(cands, i, v, stats):
            return None
    return cands


def _search(cands: Candidates, stats: Stats) -> Iterator[Candidates]:
    if all(len(c) == 1 for c in cands):
        yield cands
        return
    # minimum remaining values heuristic
    i = min((k for k in range(81) if len(cands[k]) > 1), key=lambda k: len(cands[k]))
    for d in sorted(cands[i]):
        stats.guesses += 1
        trial = [set(c) for c in cands]
        if _assign(trial, i, d, stats):
            yield from _search(trial, stats)


def solutions(grid: list[int], limit: int | None = None, stats: Stats | None = None) -> Iterator[list[int]]:
    stats = stats or Stats()
    cands = _initial(grid, stats)
    if cands is None:
        return
    for n, solved in enumerate(_search(cands, stats), start=1):
        yield [next(iter(c)) for c in solved]
        if limit is not None and n >= limit:
            return


def solve(grid: list[int], stats: Stats | None = None) -> list[int] | None:
    return next(solutions(grid, limit=1, stats=stats), None)


def count_solutions(grid: list[int], limit: int = 2) -> int:
    return sum(1 for _ in solutions(grid, limit=limit))
