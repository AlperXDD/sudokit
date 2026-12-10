# sudokit

[![CI](https://github.com/AlperXDD/sudokit/actions/workflows/ci.yml/badge.svg)](https://github.com/AlperXDD/sudokit/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.13-3776AB?logo=python&logoColor=white)
![Dependencies](https://img.shields.io/badge/dependencies-0-success)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
![License](https://img.shields.io/badge/license-MIT-blue)

A sudoku solver and puzzle generator in plain Python. Solves the classic "hardest" puzzles in
milliseconds and generates symmetric puzzles that are guaranteed to have exactly one solution.

```text
$ sudokit generate -d hard --seed 42
. . . | 4 . . | 7 . .
3 . 5 | . 7 1 | . . 6
. . . | 6 9 . | 3 1 .
------+-------+------
6 . . | . . . | . . 4
. . . | 9 2 5 | . . .
7 . . | . . . | . . 1
------+-------+------
. 8 1 | . 3 6 | . . .
9 . . | 1 8 . | 4 . 3
. . 7 | . . 9 | . . .

$ sudokit solve "53..7....6..195....98....6.8...6...34..8.3..17...2...6.6....28....419..5....8..79"
5 3 4 | 6 7 8 | 9 1 2
6 7 2 | 1 9 5 | 3 4 8
1 9 8 | 3 4 2 | 5 6 7
------+-------+------
8 5 9 | 7 6 1 | 4 2 3
4 2 6 | 8 5 3 | 7 9 1
7 1 3 | 9 2 4 | 8 5 6
------+-------+------
9 6 1 | 5 3 7 | 2 8 4
2 8 7 | 4 1 9 | 6 3 5
3 4 5 | 2 8 6 | 1 7 9
solved in 1.2 ms, 0 guess(es)

$ sudokit check puzzle.txt
23 clues, unique solution, rated hard
```

## How it works

1. **Candidates** — every cell starts with `{1..9}`.
2. **Constraint propagation** — two rules applied recursively after every assignment:
   - *naked single*: a cell with one candidate removes it from its 20 peers
   - *hidden single*: a digit with only one possible place in a row/column/box goes there
3. **Search** — if cells are still open, branch on the cell with the fewest candidates (MRV) and
   propagate again; contradictions prune the branch immediately.

Easy puzzles are solved by propagation alone (0 guesses), which is also how `rate()` estimates
difficulty.

**Generation** fills a random complete grid (diagonal boxes are independent, so they're seeded
randomly and the rest is solved), then removes cells in 180°-symmetric pairs, keeping a removal only
if the puzzle still has a unique solution. Seeds make output reproducible.

## Input format

81 cells, digits for givens and `.` or `0` for blanks. Whitespace and `| - +` are ignored, so the
pretty-printed output can be fed back in. Pass a string, a file path, or `-` for stdin.

## Library use

```python
from sudokit import parse, solve, generate, count_solutions, pretty

puzzle, solution = generate("medium", seed=1)
assert count_solutions(puzzle) == 1
print(pretty(solve(puzzle)))
```

## Development

```bash
pip install -e ".[dev]"
pytest
```

## License

MIT
