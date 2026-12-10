import io

import pytest

from sudokit import count_solutions, generate, parse, pretty, rate, solve, to_line
from sudokit.cli import main
from sudokit.grid import GridError, conflicts, peers
from sudokit.solver import Stats

EASY = "53..7....6..195....98....6.8...6...34..8.3..17...2...6.6....28....419..5....8..79"
EASY_SOLUTION = "534678912672195348198342567859761423426853791713924856961537284287419635345286179"
# A well-known hard puzzle ("AI Escargot")
HARD = "1....7.9..3..2...8..96..5....53..9...1..8...26....4...3......1..4......7..7...3.."


def is_valid_solution(grid):
    return all(v for v in grid) and not conflicts(grid)


def test_peers():
    assert len(peers(0)) == 20
    assert 80 not in peers(0) and 10 in peers(0)


def test_parse_pretty_roundtrip():
    grid = parse(EASY)
    assert parse(pretty(grid)) == grid
    assert to_line(grid) == EASY


@pytest.mark.parametrize("bad", ["123", EASY[:-1] + "x"])
def test_parse_errors(bad):
    with pytest.raises(GridError):
        parse(bad)


def test_solve_easy_without_guessing():
    stats = Stats()
    assert to_line(solve(parse(EASY), stats)) == EASY_SOLUTION
    assert stats.guesses == 0


def test_solve_hard():
    solved = solve(parse(HARD))
    assert is_valid_solution(solved)
    assert all(g in (0, s) for g, s in zip(parse(HARD), solved))


def test_conflicting_puzzle_has_no_solution():
    grid = parse(EASY)
    grid[2] = 5  # duplicate 5 in the first row
    assert conflicts(grid)
    assert solve(grid) is None


def test_count_solutions():
    assert count_solutions(parse(EASY)) == 1
    assert count_solutions([0] * 81, limit=2) == 2


@pytest.mark.parametrize("difficulty", ["easy", "hard"])
def test_generate_is_unique_and_reproducible(difficulty):
    puzzle, solution = generate(difficulty, seed=7)
    assert count_solutions(puzzle) == 1
    assert solve(puzzle) == solution
    assert is_valid_solution(solution)
    assert generate(difficulty, seed=7)[0] == puzzle
    # 180-degree symmetric blanks
    assert all((puzzle[i] == 0) == (puzzle[80 - i] == 0) for i in range(81))


def test_rate():
    assert rate(parse(EASY)) == "easy"


def test_cli_solve_and_check():
    out = io.StringIO()
    assert main(["solve", EASY, "--line"], out=out) == 0
    assert out.getvalue().strip() == EASY_SOLUTION

    out = io.StringIO()
    assert main(["check", EASY], out=out) == 0
    assert "30 clues, unique solution" in out.getvalue()

    bad = "55" + EASY[2:]
    out = io.StringIO()
    assert main(["check", bad], out=out) == 1
    assert "conflict: r1c1 and r1c2" in out.getvalue()


def test_cli_generate():
    out = io.StringIO()
    assert main(["generate", "--seed", "1", "--line", "--with-solution"], out=out) == 0
    puzzle, _, solution = out.getvalue().splitlines()
    assert len(puzzle) == len(solution) == 81
