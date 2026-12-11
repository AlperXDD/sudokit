"""sudokit command line: solve, check, hint, grade, batch, generate."""

from __future__ import annotations

import argparse
import os
import sys
import time
from collections.abc import Sequence
from typing import TextIO

from . import __version__
from .generate import GRADES, generate, generate_rated
from .grid import GridError, conflicts, parse, pretty, to_line
from .hints import next_hint
from .solver import Stats, count_solutions, solve
from .techniques import LADDER, human_solve


def _read_puzzle(arg: str) -> list[int]:
    if arg == "-":
        return parse(sys.stdin.read())
    if len(arg.replace(" ", "")) >= 81:
        return parse(arg)
    if not os.path.exists(arg) and arg and set(arg) <= set("0123456789. |-+\n"):
        return parse(arg)  # a short puzzle string: say "expected 81 cells", not "no such file"
    with open(arg, encoding="utf-8") as fh:
        return parse(fh.read())


def _hint(grid: list[int], show_all: bool, out: TextIO) -> int:
    if not show_all:
        hint = next_hint(grid)
        if hint is not None:
            print(hint, file=out)
            return 0
        # no single: show the deductions that unlock the next placement
        grading = human_solve(grid)
        shown = []
        for step in grading.steps:
            shown.append(step)
            if step.placement:
                break
        if not shown or not shown[-1].placement:
            print(
                "no step found with singles, locked candidates or naked pairs; this needs a guess", file=out
            )
            return 1
        for step in shown:
            print(step, file=out)
        return 0
    grading = human_solve(grid)
    for n, step in enumerate(grading.steps, start=1):
        print(f"{n:>2}. {step}", file=out)
    placed = sum(1 for s in grading.steps if s.placement)
    if grading.grade == "expert":
        left = grading.grid.count(0)
        print(
            f"stuck after {placed} placements with {left} cells left; "
            "needs more than singles, locked candidates and naked pairs",
            file=out,
        )
        return 1
    hardest = max(grading.counts, key=LADDER.index)
    print(f"solved in {placed} placements; hardest technique: {hardest} ({grading.grade})", file=out)
    return 0


def _grade(grid: list[int], out: TextIO) -> int:
    if count_solutions(grid, limit=2) != 1:
        print("not a proper puzzle (needs exactly one solution); see `check`", file=out)
        return 1
    grading = human_solve(grid)
    print(grading.grade, file=out)
    for technique in LADDER:
        if technique in grading.counts:
            print(f"  {technique:<18} {grading.counts[technique]}", file=out)
    if grading.grade == "expert":
        print(f"  (logic stops with {grading.grid.count(0)} cells left)", file=out)
    return 0


def _batch(source: str, out: TextIO) -> int:
    if source == "-":
        lines = sys.stdin.read().splitlines()
    else:
        with open(source, encoding="utf-8") as fh:
            lines = fh.read().splitlines()
    solved = unsolvable = invalid = 0
    times: list[float] = []
    for number, line in enumerate(lines, start=1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        try:
            grid = parse(line)
        except GridError as exc:
            invalid += 1
            print(f"line {number}: invalid: {exc}", file=out)
            continue
        started = time.perf_counter()
        result = solve(grid)
        times.append((time.perf_counter() - started) * 1000)
        if result is None:
            unsolvable += 1
            print(f"line {number}: no solution", file=out)
        else:
            solved += 1
            print(to_line(result), file=out)
    total = solved + unsolvable + invalid
    if times:
        print(
            f"{total} puzzles: {solved} solved, {unsolvable} unsolvable, {invalid} invalid; "
            f"{sum(times):.0f} ms total, {sum(times) / len(times):.1f} ms avg, {max(times):.1f} ms max",
            file=sys.stderr,
        )
    return 0 if total and solved == total else 1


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

    h = sub.add_parser("hint", help="explain the next cell a person could fill in")
    h.add_argument("puzzle")
    h.add_argument("--all", action="store_true", help="keep going and list every step")

    r = sub.add_parser("grade", help="rate a puzzle by the human techniques it needs")
    r.add_argument("puzzle")

    b = sub.add_parser("batch", help="solve one puzzle per line from a file or - for stdin")
    b.add_argument("file")

    g = sub.add_parser("generate", help="generate a puzzle with a unique solution")
    g.add_argument("-d", "--difficulty", choices=("easy", "medium", "hard"), default="medium")
    g.add_argument("--seed", type=int)
    g.add_argument("--line", action="store_true")
    g.add_argument("--with-solution", action="store_true")
    g.add_argument(
        "--rated",
        choices=GRADES,
        help="keep generating until the human-technique grade is exactly this (ignores -d)",
    )
    g.add_argument("--tries", type=int, default=200, help="give up after this many puzzles (with --rated)")

    args = p.parse_args(argv)
    try:
        if args.cmd == "generate":
            if args.rated:
                try:
                    puzzle, solution, attempts = generate_rated(args.rated, args.seed, args.tries)
                except ValueError as exc:
                    print(f"sudokit: {exc}", file=sys.stderr)
                    return 1
                grade = args.rated
            else:
                puzzle, solution = generate(args.difficulty, args.seed)
                attempts, grade = 1, human_solve(puzzle).grade
            clues = sum(1 for v in puzzle if v)
            tried = f" (after {attempts} tries)" if attempts > 1 else ""
            print(f"{clues} clues, rated {grade}{tried}", file=sys.stderr)
            fmt = to_line if args.line else pretty
            print(fmt(puzzle), file=out)
            if args.with_solution:
                print("", file=out)
                print(fmt(solution), file=out)
            return 0

        if args.cmd == "batch":
            return _batch(args.file, out)

        grid = _read_puzzle(args.puzzle)
        if args.cmd == "hint":
            return _hint(grid, args.all, out)
        if args.cmd == "grade":
            return _grade(grid, out)
        if args.cmd == "check":
            bad = conflicts(grid)
            if bad:
                for a, b in bad:
                    print(f"conflict: r{a // 9 + 1}c{a % 9 + 1} and r{b // 9 + 1}c{b % 9 + 1}", file=out)
                return 1
            n = count_solutions(grid, limit=2)
            clues = sum(1 for v in grid if v)
            label = {0: "no solution", 1: "unique solution", 2: "multiple solutions"}[n]
            print(
                f"{clues} clues, {label}" + (f", rated {human_solve(grid).grade}" if n == 1 else ""), file=out
            )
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
