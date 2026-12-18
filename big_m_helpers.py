EPSILON = 1e-9
FEASIBILITY_TOL = 1e-7  # artificial above this at the end => infeasible
CLEAN_TOL = 1e-12  # values below this are set to 0
BLAND_AFTER = 5  # degenerate pivots in a row before switching to Bland's rule


def create_coefficient(constant=0, m=0):
    return {"constant": constant, "M": m}


def add(a, b):
    return create_coefficient(a["constant"] + b["constant"], a["M"] + b["M"])


def subtract(a, b):
    return create_coefficient(a["constant"] - b["constant"], a["M"] - b["M"])


def multiply(a, scalar):
    return create_coefficient(a["constant"] * scalar, a["M"] * scalar)


def compare(a, b):
    """Return -1, 0, 1. The M part is compared first, then the constant."""
    m_diff = a["M"] - b["M"]
    if abs(m_diff) > EPSILON:
        return -1 if m_diff < 0 else 1

    constant_diff = a["constant"] - b["constant"]
    if abs(constant_diff) <= EPSILON:
        return 0
    return -1 if constant_diff < 0 else 1


def is_negative(a):
    return compare(a, create_coefficient()) < 0


def is_zero(a):
    return compare(a, create_coefficient()) == 0


def prepare_objective_row(z, table, artificial_basis):
    """
    Remove M from the artificial columns by subtracting their rows from z.

    artificial_basis: list of (row_index, column_index) of basic artificials.
    """
    for row_index, col_index in artificial_basis:
        artificial_cost = z[col_index]

        for j in range(len(z)):
            value = multiply(artificial_cost, table[row_index][j])
            z[j] = subtract(z[j], value)

    return z


def select_pivot_column(z, bland=False):
    """
    Entering column, or -1 if optimal.

    bland=False: most negative coefficient.
    bland=True : first negative coefficient (prevents cycling).
    """
    pivot_col = -1

    for j in range(len(z) - 1):
        if is_negative(z[j]):
            if bland:
                return j
            if pivot_col == -1 or compare(z[j], z[pivot_col]) < 0:
                pivot_col = j

    return pivot_col


def select_pivot_row(table, pivot_col, basis=None):
    """
    Leaving row by the minimum ratio test, or -1 if unbounded.

    Ties go to the row whose basic variable has the lowest index (if basis is given).
    """
    candidates = []

    for i in range(len(table)):
        if table[i][pivot_col] > EPSILON:
            candidates.append((table[i][-1] / table[i][pivot_col], i))

    if not candidates:
        return -1

    best_ratio = min(ratio for ratio, _ in candidates)
    tied = [i for ratio, i in candidates if ratio <= best_ratio + EPSILON]

    if basis is None:
        return tied[0]
    return min(tied, key=lambda i: basis[i])


def perform_pivot(table, z, pivot_row, pivot_col):
    pivot_element = table[pivot_row][pivot_col]

    # Normalize the pivot row
    for j in range(len(table[pivot_row])):
        table[pivot_row][j] /= pivot_element

    # Eliminate the pivot column from the other rows
    for i in range(len(table)):
        if i != pivot_row:
            factor = table[i][pivot_col]

            for j in range(len(table[i])):
                table[i][j] -= factor * table[pivot_row][j]

    # Eliminate the pivot column from the objective row
    factor = z[pivot_col]

    for j in range(len(z)):
        value = multiply(factor, table[pivot_row][j])
        z[j] = subtract(z[j], value)

    # Clean tiny floating-point noise
    for row in table:
        for j in range(len(row)):
            if abs(row[j]) < CLEAN_TOL:
                row[j] = 0.0

    for coefficient in z:
        for key in ("constant", "M"):
            if abs(coefficient[key]) < CLEAN_TOL:
                coefficient[key] = 0.0

    return table, z
