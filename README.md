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
29 clues, rated easy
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

## Hints, the way a person would solve it

`hint` shows the next cell you could fill in by hand and why, using the two techniques people
spot first: a digit with only one place left in a box/row/column (*hidden single*), or a cell
with only one digit left (*naked single*).

```text
$ sudokit hint "53..7....6..195....98....6.8...6...34..8.3..17...2...6.6....28....419..5....8..79"
r1c6 = 8  (hidden single: the only place for 8 in box 2)

$ sudokit hint puzzle.txt --all
 1. r1c6 = 8  (hidden single: the only place for 8 in box 2)
 2. r1c4 = 6  (hidden single: the only place for 6 in box 2)
 3. r3c7 = 5  (hidden single: the only place for 5 in box 3)
 ...
solved in 51 placements; hardest technique: hidden single (easy)
```

When singles run out it uses the next techniques people learn: *locked candidates* (a digit
confined to one line inside a box, or one box inside a line), *naked pairs*, *hidden pairs*,
*naked triples* and the *X-Wing*. Those steps don't fill a cell, they remove pencil marks, and
the hint says exactly which ones and why:

```text
$ sudokit hint --all "4.....8.5.3..........7......2.....6.....8.4......1.......6.3.7.5..2.....1.4......"
 ...
 4. remove 7 from r2c1, 7 from r2c3  (locked candidates: pointing: in box 3, 7 can only go in row 2, so the rest of row 2 can't be 7)
 ...
solved in 64 placements; hardest technique: locked candidates (medium)
```

If even that isn't enough it stops instead of guessing. It also catches mistakes in a half-filled
grid: a broken rule, or a cell that has no possible digit left.

## How hard is it? `grade`

`grade` rates a puzzle by the hardest technique a person needs — `easy` (singles), `medium`
(locked candidates), `hard` (naked/hidden pairs, naked triples) or `expert` (X-Wing, or beyond
what the grader knows) — and counts each step. `check` shows the same grade:

```text
$ sudokit grade "4.....8.5.3..........7......2.....6.....8.4......1.......6.3.7.5..2.....1.4......"
medium
  naked single       9
  hidden single      55
  locked candidates  7
```

Famous "hardest" puzzles like Easter Monster grade `expert`; every step the grader takes is
checked against the real solution in the test suite.

An `expert` puzzle that logic can still finish shows the X-Wing in its counts; one that is
beyond these techniques ends with "logic stops with N cells left". With `hint --all`, the
pencil-mark steps read like this:

```text
$ sudokit grade "..1..4....5.83..6........2531.2..5....4...9....5..8.3743........6..85.4....6..8.."
expert
  naked single       3
  hidden single      52
  locked candidates  3
  hidden pair        2
  x-wing             2
$ sudokit hint --all "..1..4....5.83..6........2531.2..5....4...9....5..8.3743........6..85.4....6..8.."
...
29. remove 7 from r3c4, 7 from r7c4  (hidden pair: 1 and 9 can only go in r3c4 and r7c4 in column 4, so those cells hold nothing else)
30. remove 1 from r3c6, 1 from r7c6  (x-wing: in row 2 and row 9, 1 can only go in column 6 and column 9, so the rest of those can't be 1)
...
solved in 55 placements; hardest technique: x-wing (expert)
```

## Many puzzles at once

`batch` reads one puzzle per line (`#` comments and blank lines are skipped) from a file or stdin,
prints one solution line each, and a summary on stderr. Three of the best-known "hardest"
puzzles — Arto Inkala's 2012 puzzle, AI Escargot and Easter Monster:

```text
$ sudokit batch hardest.txt
812753649943682175675491283154237896369845721287169534521974368438526917796318452
162857493534129678789643521475312986913586742628794135356478219241935867897261354
174385962293467158586192734451923876928674315367851249719548623635219487842736591
3 puzzles: 3 solved, 0 unsolvable, 0 invalid; 41 ms total, 13.8 ms avg, 20.5 ms max
```

Invalid lines and unsolvable puzzles are reported with their line number; the exit code is `0` only
if every puzzle was solved.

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


## Puzzles that are actually hard: `--rated`

`-d` only sets the clue count, and clue count says little: the `-d hard` puzzle above still
falls to singles. `--rated` keeps generating until `human_solve` gives exactly that grade
(the grade goes to stderr either way):

```text
$ sudokit generate --rated expert --seed 3
26 clues, rated expert (after 4 tries)
. . . | . . . | . 6 9
. 8 . | . 3 5 | . . .
7 . . | 1 . . | 2 . .
------+-------+------
. . 9 | 7 2 . | . . .
. . 7 | 8 . 4 | 9 . .
. . . | . 1 9 | 3 . .
------+-------+------
. . 2 | . . 7 | . . 4
. . . | 9 4 . | . 3 .
5 6 . | . . . | . . .
```

`medium`, `hard` and `expert` are rare among random puzzles, about one
in forty; it gives up after `--tries` (default 200) with exit code 1. In Python:
`generate_rated("expert", seed=3)` returns `(puzzle, solution, attempts)`.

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
