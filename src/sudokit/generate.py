"""Generate puzzles with exactly one solution."""

from __future__ import annotations

import random

from .solver import Stats, count_solutions, solve
from .techniques import human_solve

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


GRADES = ("easy", "medium", "hard", "expert")


def generate_rated(grade: str, seed: int | None = None, tries: int = 200) -> tuple[list[int], list[int], int]:
    """Generate until the human-technique grade (see `human_solve`) is exactly `grade`.

    Clue count alone says little about how hard a puzzle feels: most 26-clue puzzles still fall
    to singles. Returns (puzzle, solution, attempts); raises ValueError after `tries` misses.
    """
    if grade not in GRADES:
        raise ValueError(f"grade must be one of {', '.join(GRADES)}")
    if tries < 1:
        raise ValueError("tries must be at least 1")
    rng = random.Random(seed)
    difficulty = "easy" if grade == "easy" else "hard"
    for attempt in range(1, tries + 1):
        puzzle, solution = generate(difficulty, rng.randrange(2**32))
        if human_solve(puzzle).grade == grade:
            return puzzle, solution, attempt
    raise ValueError(f"no {grade} puzzle in {tries} tries; raise --tries or pick another grade")
