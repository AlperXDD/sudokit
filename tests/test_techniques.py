import io

import pytest

from sudokit.cli import main
from sudokit.grid import GridError, parse
from sudokit.solver import solve
from sudokit.techniques import _State, human_solve

EASY = "53..7....6..195....98....6.8...6...34..8.3..17...2...6.6....28....419..5....8..79"
MEDIUM = "4.....8.5.3..........7......2.....6.....8.4......1.......6.3.7.5..2.....1.4......"
EXPERT = "1.......2.9.4...5...6...7...5.9.3.......7.......85..4.7.....6...3...9.8...2.....1"


@pytest.mark.parametrize("puzzle, grade", [(EASY, "easy"), (MEDIUM, "medium"), (EXPERT, "expert")])
def test_grades(puzzle, grade):
    assert human_solve(parse(puzzle)).grade == grade


@pytest.mark.parametrize("puzzle", [EASY, MEDIUM])
def test_every_step_is_sound(puzzle):
    grid = parse(puzzle)
    solution = solve(grid)
    grading = human_solve(grid)
    assert grading.grid == solution
    for step in grading.steps:
        if step.placement:
            cell, digit = step.placement
            assert solution[cell] == digit
        for cell, digit in step.eliminations:
            assert solution[cell] != digit  # never removes the true digit


def test_locked_candidates_explanation():
    steps = human_solve(parse(MEDIUM)).steps
    locked = next(s for s in steps if s.technique == "locked candidates")
    assert locked.placement is None and locked.eliminations
    assert str(locked).startswith("remove ")
    assert ("pointing:" in locked.reason) or ("claiming:" in locked.reason)


def test_naked_pair_found():
    # r1c1 and r1c2 can only be 1 or 2, so no other cell in row 1 may hold 1 or 2
    state = _State([0] * 81)
    for i in range(81):
        state.cands[i] = set(range(1, 10))
    state.cands[0] = {1, 2}
    state.cands[1] = {1, 2}
    step = state.naked_pair()
    assert step is not None and step.technique == "naked pair"
    assert (2, 1) in step.eliminations and (8, 2) in step.eliminations
    assert all(cell not in (0, 1) for cell, _ in step.eliminations)
    assert "r1c1 and r1c2 must hold 1 and 2" in step.reason


def test_rejects_broken_grid():
    with pytest.raises(GridError):
        human_solve(parse("55" + "." * 79))


def run(*argv):
    out = io.StringIO()
    return main(list(argv), out=out), out.getvalue().splitlines()


def test_cli_grade():
    code, lines = run("grade", MEDIUM)
    assert code == 0 and lines[0] == "medium"
    assert any(line.strip().startswith("locked candidates") for line in lines)
    code, lines = run("grade", EXPERT)
    assert lines[0] == "expert" and "logic stops" in lines[-1]
    assert run("grade", "." * 81)[0] == 1


def test_cli_hint_shows_unlocking_deductions():
    # play the medium puzzle forward until singles run out, then ask for a hint
    grading = human_solve(parse(MEDIUM))
    first_hard = next(k for k, s in enumerate(grading.steps) if s.technique == "locked candidates")
    grid = parse(MEDIUM)
    for step in grading.steps[:first_hard]:
        cell, digit = step.placement
        grid[cell] = digit
    code, lines = run("hint", "".join(str(d) if d else "." for d in grid))
    assert code == 0
    assert lines[0].startswith("remove ")
    assert " = " in lines[-1]


def test_cli_check_uses_human_grade():
    assert run("check", MEDIUM)[1] == ["17 clues, unique solution, rated medium"]
