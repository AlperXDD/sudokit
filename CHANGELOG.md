# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/).

## [0.2.0] - 2026-12-10

### Added
- `sudokit hint`: the next cell a person could fill in, with the reason (hidden or naked
  single); `--all` walks through every step or reports where singles stop being enough.
- `sudokit batch`: solve one puzzle per line from a file or stdin, with a timing summary.
- `sudokit.hints` module: `candidates()`, `next_hint()` and `solve_with_singles()`.

## [0.1.0]

### Added
- First release: solver, uniqueness check, difficulty rating and generator.
