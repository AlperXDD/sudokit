import pytest

from sudokit import generate_rated, human_solve
from sudokit.cli import main
from sudokit.grid import GridError, parse


def test_rated_generation_matches_the_grade():
    puzzle, solution, attempts = generate_rated("expert", seed=3)
    assert human_solve(puzzle).grade == "expert"
    assert attempts >= 1
    assert all(p in (0, s) for p, s in zip(puzzle, solution, strict=True))


def test_rated_generation_is_reproducible():
    assert generate_rated("expert", seed=5)[0] == generate_rated("expert", seed=5)[0]


def test_rated_gives_up_cleanly():
    with pytest.raises(ValueError, match="no medium puzzle in 1 tries"):
        generate_rated("medium", seed=0, tries=1)


@pytest.mark.parametrize("bad", [{"grade": "insane"}, {"grade": "easy", "tries": 0}])
def test_rated_rejects_bad_arguments(bad):
    with pytest.raises(ValueError):
        generate_rated(**bad)


def test_cli_generate_reports_the_grade(capsys):
    assert main(["generate", "--rated", "expert", "--seed", "3", "--line"]) == 0
    captured = capsys.readouterr()
    assert "rated expert" in captured.err
    assert len(captured.out.strip()) == 81


def test_cli_generate_gives_up_with_exit_1(capsys):
    assert main(["generate", "--rated", "medium", "--seed", "0", "--tries", "1"]) == 1
    assert "no medium puzzle" in capsys.readouterr().err


@pytest.mark.parametrize("ch", ["²", "٣", "x"])
def test_non_ascii_digits_are_grid_errors(ch):
    with pytest.raises(GridError, match="invalid character"):
        parse(ch + "." * 80)


def test_short_puzzle_string_says_how_many_cells(capsys):
    assert main(["check", "123"]) == 2
    assert "expected 81 cells, got 3" in capsys.readouterr().err
