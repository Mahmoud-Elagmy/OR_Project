from big_m_helpers import (
    BLAND_AFTER,
    EPSILON,
    FEASIBILITY_TOL,
    perform_pivot,
    prepare_objective_row,
    select_pivot_column,
    select_pivot_row,
)


def _artificial_left(table, basis, artificial_cols):
    # True if an artificial variable is still basic with a positive value.
    return any(
        basis[i] in artificial_cols and table[i][-1] > FEASIBILITY_TOL
        for i in range(len(basis))
    )


def _snapshot(iteration, pivot_col, pivot_row, table, z, basis):
    return {
        "iteration": iteration,
        "pivot_col": pivot_col,
        "pivot_row": pivot_row,
        "table": [row.copy() for row in table],
        "z": [coefficient.copy() for coefficient in z],
        "basis": basis.copy(),
    }


def solve_big_m(table, z, basis, artificial_cols, max_iterations=1000):

    table = [row.copy() for row in table]
    z = [coefficient.copy() for coefficient in z]
    basis = basis.copy()

    # Make the objective row consistent with the artificial basis
    artificial_basis = [
        (i, basis[i]) for i in range(len(basis)) if basis[i] in artificial_cols
    ]
    z = prepare_objective_row(z, table, artificial_basis)

    history = [_snapshot(0, None, None, table, z, basis)]
    degenerate_streak = 0

    for iteration in range(1, max_iterations + 1):
        pivot_col = select_pivot_column(z, bland=degenerate_streak >= BLAND_AFTER)

        if pivot_col == -1:
            if _artificial_left(table, basis, artificial_cols):
                return "Infeasible", table, z, basis, history
            return "Optimal", table, z, basis, history

        pivot_row = select_pivot_row(table, pivot_col, basis)

        if pivot_row == -1:
            # A positive artificial means the problem is infeasible, not unbounded
            if _artificial_left(table, basis, artificial_cols):
                return "Infeasible", table, z, basis, history
            return "Unbounded", table, z, basis, history

        if table[pivot_row][-1] <= EPSILON:
            degenerate_streak += 1
        else:
            degenerate_streak = 0

        table, z = perform_pivot(table, z, pivot_row, pivot_col)
        basis[pivot_row] = pivot_col
        history.append(_snapshot(iteration, pivot_col, pivot_row, table, z, basis))

    return "Iteration Limit", table, z, basis, history
