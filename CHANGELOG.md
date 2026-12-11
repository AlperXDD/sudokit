# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/).

## [0.5.0] - 2026-12-12

### Added
- Three more human techniques in `hint`, `grade` and `human_solve`: hidden pairs, naked
  triples (both grade `hard`) and the X-Wing (grade `expert`), each explained step by step.
  Puzzles that used to stop with "needs a guess" can now be finished and explained; every step
  is checked against the real solution in the tests.

### Changed
- `expert` now covers puzzles that need an X-Wing as well as those beyond the grader. `grade`
  prints "logic stops" only when the puzzle really can't be finished.

## [0.4.0] - 2026-12-12

### Added
- `generate --rated easy|medium|hard|expert` and `generate_rated()`: generate until the
  human-technique grade matches, giving up after `--tries`.
- `generate` prints the clue count and grade on stderr.

### Fixed
- `-d hard` was mostly puzzles that `grade` calls easy; the README now says what `-d` means
  and `--rated` gives the real thing.
- Non-ASCII digits such as `²` crashed `parse` with a bare ValueError (and a traceback in
  the CLI); they are an "invalid character" GridError now.
- A short puzzle string like `sudokit check 123` reported "No such file or directory"; it
  now says "expected 81 cells, got 3".

## [0.3.0] - 2026-12-11

### Added
- Human-technique solver (`human_solve`): singles, locked candidates (pointing and claiming)
  and naked pairs, each step explained; elimination steps list the pencil marks they remove.
- `sudokit grade PUZZLE`: easy / medium / hard / expert by the hardest technique needed, with
  per-technique counts. `check` now shows this grade.
- `hint` explains the deductions that unlock the next placement when no single is left;
  `hint --all` keeps going past singles.

## [0.2.0] - 2026-12-10

### Added
- `sudokit hint`: the next cell a person could fill in, with the reason (hidden or naked
  single); `--all` walks through every step or reports where singles stop being enough.
- `sudokit batch`: solve one puzzle per line from a file or stdin, with a timing summary.
- `sudokit.hints` module: `candidates()`, `next_hint()` and `solve_with_singles()`.

## [0.1.0]

### Added
- First release: solver, uniqueness check, difficulty rating and generator.
