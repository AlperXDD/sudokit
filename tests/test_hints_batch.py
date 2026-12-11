import io

import pytest

from sudokit.cli import main
from sudokit.grid import GridError, parse
from sudokit.hints import candidates, next_hint, solve_with_singles
from sudokit.solver import solve

EASY = "53..7....6..195....98....6.8...6...34..8.3..17...2...6.6....28....419..5....8..79"
EASY_SOLUTION = "534678912672195348198342567859761423426853791713924856961537284287419635345286179"
HARD = "1....7.9..3..2...8..96..5....53..9...1..8...26....4...3......1..4......7..7...3.."


def test_candidates_of_filled_and_empty_cells():
    grid = parse(EASY)
    cands = candidates(grid)
    assert cands[0] == frozenset()  # r1c1 is given
    assert cands[2] == {1, 2, 4}  # r1c3


def test_every_hint_agrees_with_the_solution():
    grid = parse(EASY)
    solution = parse(EASY_SOLUTION)
    steps, result = solve_with_singles(grid)
    assert result == solution
    assert all(solution[h.index] == h.digit for h in steps)
    assert len(steps) == grid.count(0)


def test_first_hint_text():
    hint = next_hint(parse(EASY))
    assert hint is not None
    assert str(hint).startswith(f"r{hint.index // 9 + 1}c{hint.index % 9 + 1} = {hint.digit}")
    assert hint.technique in ("hidden single", "naked single")


def test_hard_puzzle_gets_stuck_but_hints_stay_correct():
    grid = parse(HARD)
    solution = solve(grid)
    steps, result = solve_with_singles(grid)
    assert 0 in result
    assert all(solution[h.index] == h.digit for h in steps)


def test_hint_rejects_broken_grids():
    bad = "55" + "." * 79
    with pytest.raises(GridError, match="breaks a rule"):
        next_hint(parse(bad))
    # no conflict, but r1c9 has no possible digit left
    dead = "12345678." + "........9" + "." * 63
    with pytest.raises(GridError, match="r1c9 has no possible digit"):
        next_hint(parse(dead))


def test_cli_hint():
    out = io.StringIO()
    assert main(["hint", EASY, "--all"], out=out) == 0
    assert (
        out.getvalue().rstrip().endswith("solved in 51 placements; hardest technique: hidden single (easy)")
    )
    out = io.StringIO()
    assert main(["hint", HARD, "--all"], out=out) == 1
    assert "needs more than singles, locked candidates, pairs, triples or X-Wings" in out.getvalue()


def test_cli_batch(tmp_path, capsys):
    f = tmp_path / "puzzles.txt"
    f.write_text(f"# comment\n{EASY}\n\n{HARD}\n{'55' + '.' * 79}\nnot a puzzle\n", encoding="utf-8")
    assert main(["batch", str(f)]) == 1
    captured = capsys.readouterr()
    lines = captured.out.splitlines()
    assert lines[0] == EASY_SOLUTION
    assert len(lines[1]) == 81 and "." not in lines[1]
    assert lines[2] == "line 5: no solution"
    assert lines[3].startswith("line 6: invalid")
    assert captured.err.startswith("4 puzzles: 2 solved, 1 unsolvable, 1 invalid")


def test_cli_batch_all_solved(tmp_path):
    f = tmp_path / "p.txt"
    f.write_text(EASY + "\n", encoding="utf-8")
    assert main(["batch", str(f)], out=io.StringIO()) == 0
