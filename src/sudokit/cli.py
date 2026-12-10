"""sudokit command line: solve, check, generate."""

from __future__ import annotations

import argparse
import sys
import time
from collections.abc import Sequence
from typing import TextIO

from . import __version__
from .generate import generate, rate
from .grid import GridError, conflicts, parse, pretty, to_line
from .solver import Stats, count_solutions, solve


def _read_puzzle(arg: str) -> list[int]:
    if arg == "-":
        return parse(sys.stdin.read())
    if len(arg.replace(" ", "")) >= 81:
        return parse(arg)
    with open(arg, encoding="utf-8") as fh:
        return parse(fh.read())


def main(argv: Sequence[str] | None = None, out: TextIO | None = None) -> int:
    out = out or sys.stdout
    p = argparse.ArgumentParser(prog="sudokit", description="Solve, check and generate sudoku puzzles.")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("solve", help="solve a puzzle (81-char string, file, or - for stdin)")
    s.add_argument("puzzle")
    s.add_argument("--line", action="store_true", help="print the solution as one line")

    c = sub.add_parser("check", help="validate a puzzle: conflicts, solvability, uniqueness")
    c.add_argument("puzzle")

    g = sub.add_parser("generate", help="generate a puzzle with a unique solution")
    g.add_argument("-d", "--difficulty", choices=("easy", "medium", "hard"), default="medium")
    g.add_argument("--seed", type=int)
    g.add_argument("--line", action="store_true")
    g.add_argument("--with-solution", action="store_true")

    args = p.parse_args(argv)
    try:
        if args.cmd == "generate":
            puzzle, solution = generate(args.difficulty, args.seed)
            fmt = to_line if args.line else pretty
            print(fmt(puzzle), file=out)
            if args.with_solution:
                print("", file=out)
                print(fmt(solution), file=out)
            return 0

        grid = _read_puzzle(args.puzzle)
        if args.cmd == "check":
            bad = conflicts(grid)
            if bad:
                for a, b in bad:
                    print(f"conflict: r{a // 9 + 1}c{a % 9 + 1} and r{b // 9 + 1}c{b % 9 + 1}", file=out)
                return 1
            n = count_solutions(grid, limit=2)
            clues = sum(1 for v in grid if v)
            label = {0: "no solution", 1: "unique solution", 2: "multiple solutions"}[n]
            print(f"{clues} clues, {label}" + (f", rated {rate(grid)}" if n == 1 else ""), file=out)
            return 0 if n == 1 else 1

        stats = Stats()
        started = time.perf_counter()
        solved = solve(grid, stats)
        elapsed = (time.perf_counter() - started) * 1000
        if solved is None:
            print("no solution", file=out)
            return 1
        print(to_line(solved) if args.line else pretty(solved), file=out)
        print(f"solved in {elapsed:.1f} ms, {stats.guesses} guess(es)", file=sys.stderr)
        return 0
    except (GridError, OSError) as exc:
        print(f"sudokit: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
