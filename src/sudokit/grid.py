"""Grid representation, parsing and formatting."""

from __future__ import annotations

from functools import cache

DIGITS = frozenset(range(1, 10))


class GridError(ValueError):
    pass


@cache
def peers(index: int) -> frozenset[int]:
    """Indices sharing a row, column or box with `index` (excluding itself)."""
    r, c = divmod(index, 9)
    br, bc = 3 * (r // 3), 3 * (c // 3)
    row = {r * 9 + i for i in range(9)}
    col = {i * 9 + c for i in range(9)}
    box = {(br + i) * 9 + bc + j for i in range(3) for j in range(3)}
    return frozenset((row | col | box) - {index})


UNITS: tuple[tuple[int, ...], ...] = (
    tuple(tuple(r * 9 + c for c in range(9)) for r in range(9))
    + tuple(tuple(r * 9 + c for r in range(9)) for c in range(9))
    + tuple(
        tuple((br + i) * 9 + bc + j for i in range(3) for j in range(3))
        for br in (0, 3, 6)
        for bc in (0, 3, 6)
    )
)


def parse(text: str) -> list[int]:
    """Accept 81 cells; digits 1-9 are givens, '0' or '.' are blanks.
    Whitespace, '|', '-' and '+' are ignored so pretty-printed grids round-trip."""
    cells = [ch for ch in text if ch not in " \t\r\n|-+"]
    if len(cells) != 81:
        raise GridError(f"expected 81 cells, got {len(cells)}")
    grid: list[int] = []
    for ch in cells:
        if ch in ".0":
            grid.append(0)
        elif ch in "123456789":  # not isdigit(): '²' or '٣' are digits to Python
            grid.append(int(ch))
        else:
            raise GridError(f"invalid character {ch!r}")
    return grid


def conflicts(grid: list[int]) -> list[tuple[int, int]]:
    """Pairs of cell indices that hold the same digit in one unit."""
    found = []
    for i, v in enumerate(grid):
        if v:
            found.extend((i, j) for j in peers(i) if j > i and grid[j] == v)
    return sorted(found)


def to_line(grid: list[int]) -> str:
    return "".join(str(v) if v else "." for v in grid)


def pretty(grid: list[int]) -> str:
    lines = []
    for r in range(9):
        if r and r % 3 == 0:
            lines.append("------+-------+------")
        row = [str(v) if v else "." for v in grid[r * 9 : r * 9 + 9]]
        lines.append(" | ".join(" ".join(row[i : i + 3]) for i in (0, 3, 6)))
    return "\n".join(lines)
