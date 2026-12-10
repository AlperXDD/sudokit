"""Generate puzzles with exactly one solution."""

from __future__ import annotations

import random

from .solver import Stats, count_solutions, solve

DIFFICULTY_CLUES = {"easy": 40, "medium": 32, "hard": 26}


def full_grid(rng: random.Random) -> list[int]:
    """A random complete grid: seed the diagonal boxes randomly, then solve."""
    grid = [0] * 81
    for b in (0, 4, 8):
        digits = rng.sample(range(1, 10), 9)
        br, bc = 3 * (b // 3), 3 * (b % 3)
        for k, d in enumerate(digits):
            grid[(br + k // 3) * 9 + bc + k % 3] = d
    solved = solve(grid)
    assert solved is not None  # independent boxes are always completable
    return solved


def generate(difficulty: str = "medium", seed: int | None = None) -> tuple[list[int], list[int]]:
    """Return (puzzle, solution). Removes cells in symmetric pairs while the
    solution stays unique, stopping near the target clue count."""
    if difficulty not in DIFFICULTY_CLUES:
        raise ValueError(f"difficulty must be one of {', '.join(DIFFICULTY_CLUES)}")
    rng = random.Random(seed)
    solution = full_grid(rng)
    puzzle = solution[:]
    target = DIFFICULTY_CLUES[difficulty]

    order = list(range(41))  # cell i and its 180-degree twin 80-i
    rng.shuffle(order)
    for i in order:
        if sum(1 for v in puzzle if v) <= target:
            break
        twin = 80 - i
        saved = puzzle[i], puzzle[twin]
        puzzle[i] = puzzle[twin] = 0
        if count_solutions(puzzle, limit=2) != 1:
            puzzle[i], puzzle[twin] = saved
    return puzzle, solution


def rate(puzzle: list[int]) -> str:
    """Rough difficulty from how much guessing the solver needed."""
    stats = Stats()
    if solve(puzzle, stats) is None:
        return "unsolvable"
    if stats.guesses == 0:
        return "easy"
    return "medium" if stats.guesses < 10 else "hard"
