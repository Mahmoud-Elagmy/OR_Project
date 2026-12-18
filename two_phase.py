tol = 1e-9

# Make the pivot element 1 and clear the rest of its column
def pivot(table, z, basis, row, col):
    p = table[row][col]
    table[row] = [x / p for x in table[row]]
    for r in table + [z]:
        if r is not table[row]:
            f = r[col]
            r[:] = [x - f * y for x, y in zip(r, table[row])]
    basis[row] = col


# Price out the basic variables, then pivot until no entry in z is negative
def simplex(table, z, basis, max_iter=1000):
    for row, var in zip(table, basis):
        f = z[var]
        z[:] = [x - f * y for x, y in zip(z, row)]

    for _ in range(max_iter):
        col = min(range(len(z) - 1), key=lambda j: z[j])   
        if z[col] >= -tol:
            return True                                    
        ratios = [(r[-1] / r[col], i) for i, r in enumerate(table) if r[col] > tol]
        if not ratios:
            return False                                   
        pivot(table, z, basis, min(ratios)[1], col)        
    raise RuntimeError("Iteration limit reached")


def two_phase(A, b, c, signs):
    assert c and A and len(A) == len(b) == len(signs), "invalid input dimensions"
    assert all(len(a) == len(c) for a in A), "invalid input dimensions"
    flip = {"<=": ">=", ">=": "<=", "=": "="}
    rows = []
    for a, value, sign in zip(A, b, signs):
        if value < 0:                                      
            a, value, sign = [-x for x in a], -value, flip[sign]
        rows.append((a, value, sign))

    # Column order: decision variables, slack/surplus, then artificial
    n = len(c)
    real = n + sum(sign != "=" for _, _, sign in rows)     # columns that are not artificial
    total = real + sum(sign != "<=" for _, _, sign in rows)

    table, basis = [], []
    s, art = n, real
    for a, value, sign in rows:
        row = [float(x) for x in a] + [0.0] * (total - n) + [float(value)]
        if sign != "=":
            row[s] = 1.0 if sign == "<=" else -1.0
            s += 1
        if sign == "<=":
            basis.append(s - 1)
        else:
            row[art] = 1.0
            basis.append(art)
            art += 1
        table.append(row)

    # Phase I: drive the artificial variables to zero
    z = [0.0] * real + [1.0] * (total - real) + [0.0]
    simplex(table, z, basis)
    if z[-1] < -tol:
        print("Infeasible Problem")
        return None

    # Remove any artificial still in the basis; a row with nothing to pivot on is redundant
    for i in reversed(range(len(table))):
        if basis[i] >= real:
            col = next((j for j in range(real) if abs(table[i][j]) > tol), None)
            if col is None:
                del table[i], basis[i]
            else:
                pivot(table, z, basis, i, col)

    # Phase II: drop the artificial columns and use the real objective
    table = [row[:real] + row[-1:] for row in table]
    z = [-float(x) for x in c] + [0.0] * (real - n + 1)
    if not simplex(table, z, basis):
        print("Unbounded Problem")
        return None

    solution = [0.0] * n
    for row, var in zip(table, basis):
        if var < n:
            solution[var] = row[-1]

    print("\nOptimal Solution Found")
    for i, x in enumerate(solution, 1):
        print(f"x{i} = {round(x, 6)}")
    print("Maximum Z =", round(z[-1], 6))
    return solution, z[-1]

# Cisco example: routers, processors, switches, hubs
# Example
#A: constrains
A = [
    [1, 1],
    [1, 2],
    [1, 0]
]

#B: RHS
b = [4, 8, 5]

#c: objective function 
c = [3, 2]
signs = [">=", "<=", "<="]

two_phase(A, b, c, signs)