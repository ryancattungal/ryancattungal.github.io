# Copyright (c) 2026 Ryan Cattungal.
# All rights reserved.
"""
Reduced Row Echelon Form (RREF) calculator for a 3x4 augmented matrix.

Each row is [x1, x2, x3 | b]. All arithmetic uses Fraction, so results are
exact (1/3 stays 1/3 instead of becoming 0.3333333).
"""

from fractions import Fraction

ROWS, COLS = 3, 4          # 3 equations, 3 variables + the b column
NUM_VARS = COLS - 1        # x1, x2, x3


def rref(matrix):
    """Return the RREF of a 3x4 augmented matrix (the input is not modified)."""
    # --- Validate shape -----------------------------------------------------
    if len(matrix) != ROWS or any(len(row) != COLS for row in matrix):
        raise ValueError("Matrix must be 3x4: three rows of [x1, x2, x3, b].")

    # Copy and convert every entry to an exact Fraction.
    # Fraction(str(...)) lets inputs like 0.5 or "2/3" work cleanly.
    m = [[Fraction(str(v)) for v in row] for row in matrix]

    pivot_row = 0
    # Look for pivots only in the variable columns (x1, x2, x3).
    # If a row ends up as [0 0 0 | nonzero], that row is the "no solution" signal.
    for col in range(NUM_VARS):
        if pivot_row >= ROWS:
            break

        # Edge case: pivot is zero -> find a row below with a nonzero entry and swap.
        swap_row = None
        for r in range(pivot_row, ROWS):
            if m[r][col] != 0:
                swap_row = r
                break
        if swap_row is None:
            continue  # whole column is zero below this point -> free variable
        m[pivot_row], m[swap_row] = m[swap_row], m[pivot_row]

        # Scale the pivot row so the pivot becomes 1 (this is where fractions appear).
        pivot = m[pivot_row][col]
        m[pivot_row] = [v / pivot for v in m[pivot_row]]

        # Eliminate this column in every other row (above AND below -> "reduced").
        for r in range(ROWS):
            if r != pivot_row and m[r][col] != 0:
                factor = m[r][col]
                m[r] = [a - factor * b for a, b in zip(m[r], m[pivot_row])]

        pivot_row += 1

    # If an inconsistent row exists, scale it so b becomes 1 (standard RREF form)
    # and clear that column in the rows above.
    for r in range(ROWS):
        if all(v == 0 for v in m[r][:NUM_VARS]) and m[r][-1] != 0:
            m[r] = [v / m[r][-1] for v in m[r]]
            for other in range(ROWS):
                if other != r and m[other][-1] != 0:
                    factor = m[other][-1]
                    m[other] = [a - factor * b for a, b in zip(m[other], m[r])]
            break

    # Edge case: rows of all zeros get moved to the bottom.
    m.sort(key=lambda row: all(v == 0 for v in row))
    return m


def solve(matrix):
    """Row-reduce, then classify the system: unique, infinite, or no solution."""
    R = rref(matrix)

    # No solution: a row that says 0 = nonzero.
    for row in R:
        if all(v == 0 for v in row[:NUM_VARS]) and row[-1] != 0:
            return R, "no solution", None

    # Find which variable each nonzero row's pivot belongs to.
    pivots = {}  # column index -> row index
    for r, row in enumerate(R):
        for c in range(NUM_VARS):
            if row[c] != 0:
                pivots[c] = r
                break

    if len(pivots) == NUM_VARS:
        solution = {f"x{c + 1}": R[pivots[c]][-1] for c in range(NUM_VARS)}
        return R, "unique solution", solution

    # Infinitely many solutions: express pivot variables in terms of free ones.
    free = [c for c in range(NUM_VARS) if c not in pivots]
    solution = {}
    for c in range(NUM_VARS):
        name = f"x{c + 1}"
        if c in free:
            solution[name] = f"{name} is free"
            continue
        row = R[pivots[c]]
        expr = fmt(row[-1]) if row[-1] != 0 else ""
        for f in free:
            coef = -row[f]
            if coef == 0:
                continue
            sign = " - " if coef < 0 else " + "
            mag = abs(coef)
            term = f"x{f + 1}" if mag == 1 else f"{fmt(mag)}*x{f + 1}"
            if expr == "":
                expr = ("-" if coef < 0 else "") + term
            else:
                expr += sign + term
        solution[name] = expr or "0"
    return R, "infinitely many solutions", solution


def fmt(x):
    """Show a Fraction as '3' or '-2/3' instead of 'Fraction(-2, 3)'."""
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def print_matrix(m):
    width = max(len(fmt(v)) for row in m for v in row)
    for row in m:
        left = "  ".join(fmt(v).rjust(width) for v in row[:NUM_VARS])
        print(f"[ {left} | {fmt(row[-1]).rjust(width)} ]")


def report(title, matrix):
    print(f"=== {title} ===")
    print("Input:")
    print_matrix([[Fraction(str(v)) for v in row] for row in matrix])
    R, kind, solution = solve(matrix)
    print("RREF:")
    print_matrix(R)
    print(f"Result: {kind}")
    if solution:
        for var, val in solution.items():
            print(f"  {var} = {fmt(val) if isinstance(val, Fraction) else val}")
    print()


if __name__ == "__main__":
 # Test cases covering different matrix configurations.
    report("Unique solution", [[2, 1, -1, 8], [-3, -1, 2, -11], [-2, 1, 2, -3]])
    report("Zero pivot (needs a row swap)", [[0, 2, 1, 7], [1, 1, 1, 6], [2, 1, 3, 13]])
    report("Row of all zeros", [[1, 2, 3, 6], [2, 4, 6, 12], [0, 1, 1, 2]])
    report("Infinitely many solutions", [[1, 2, -1, 3], [2, 4, -2, 6], [3, 6, -3, 9]])
    report("No solution", [[1, 1, 1, 3], [2, 2, 2, 7], [1, -1, 0, 1]])
    report("Produces fractions", [[3, 2, 1, 1], [2, 3, 1, 2], [1, 1, 3, 3]])
