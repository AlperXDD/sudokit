import io

from sudokit.cli import main
from sudokit.grid import parse
from sudokit.solver import solve
from sudokit.techniques import _State, human_solve

# generated with seed 395; logic alone needs a hidden pair and an X-Wing to finish it
NEEDS_X_WING = "..1..4....5.83..6........2531.2..5....4...9....5..8.3743........6..85.4....6..8.."


def empty_state():
    return _State([0] * 81)


def test_x_wing_puzzle_is_solved_by_logic_and_every_step_is_right():
    grid = parse(NEEDS_X_WING)
    solution = solve(grid)
    grading = human_solve(grid)
    assert 0 not in grading.grid and grading.grid == solution
    assert grading.grade == "expert"
    assert {"hidden pair", "x-wing"} <= set(grading.counts)
    for step in grading.steps:
        if step.placement:
            assert solution[step.placement[0]] == step.placement[1]
        assert all(solution[i] != d for i, d in step.eliminations)


def test_hidden_pair():
    state = empty_state()
    for i in range(9):
        state.cands[i] = {1, 2, 5, 6} if i < 2 else set(range(3, 10))
    step = state.hidden_pair()
    assert step.technique == "hidden pair"
    assert step.eliminations == ((0, 5), (0, 6), (1, 5), (1, 6))
    assert "1 and 2 can only go in r1c1 and r1c2" in step.reason


def test_naked_triple():
    state = empty_state()
    state.cands[0], state.cands[1], state.cands[2] = {1, 2}, {2, 3}, {1, 3}
    step = state.naked_triple()
    assert step.technique == "naked triple"
    assert (3, 1) in step.eliminations and (8, 3) in step.eliminations
    assert all(cell in range(3, 9) for cell, _ in step.eliminations)


def test_x_wing():
    state = empty_state()
    for row in (0, 4):
        for col in range(9):
            if col not in (2, 6):
                state.cands[row * 9 + col].discard(5)
    step = state.x_wing()
    assert step.technique == "x-wing"
    cells = {cell for cell, digit in step.eliminations}
    assert all(digit == 5 for _, digit in step.eliminations)
    assert cells == {r * 9 + c for r in range(9) for c in (2, 6)} - {2, 6, 38, 42}


def test_grade_lists_the_new_techniques():
    out = io.StringIO()
    assert main(["grade", NEEDS_X_WING], out=out) == 0
    text = out.getvalue()
    assert text.startswith("expert\n")
    assert "x-wing" in text and "hidden pair" in text
    assert "logic stops" not in text
