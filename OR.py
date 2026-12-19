from flask import Flask, request, jsonify, render_template
import copy

app = Flask(__name__)
def simplex(table, z):
    steps = []
    while not all(x >= -1e-9 for x in z[:-1]):
        pivot_col = z[:-1].index(min(z[:-1]))
        ratios = []
        for row in table:
            if row[pivot_col] > 1e-9 :
                ratios.append(row[-1] / row[pivot_col])
            else:
                ratios.append(float("inf"))

        min_ratio = min(ratios)
        if min_ratio == float("inf"):
            return {"status": "unbounded", "steps": steps}

        ratios_send=[]
        for r in ratios:
            if r == float("inf"):
                ratios_send.append(None)
            else:
                ratios_send.append(r)

        pivot_row = ratios.index(min_ratio)
        pivot_el = table[pivot_row][pivot_col]

        before_table = [r.copy() for r in table]
        before_z = z.copy()

        for i in range(len(table[pivot_row])):
            table[pivot_row][i] /= pivot_el

        for i in range(len(table)):
            if i != pivot_row:
                n = table[i][pivot_col]
                for j in range(len(table[i])):
                    table[i][j] -= n * table[pivot_row][j]

        nz = z[pivot_col]
        for i in range(len(z)):
            z[i] -= nz * table[pivot_row][i]

        steps.append({
            "pivot_row": pivot_row,
            "pivot_col": pivot_col,
            "pivot_el": pivot_el,
            "ratios":ratios_send,
            "before":before_table,
            "before_z":before_z,
            "table": [r.copy() for r in table],
            "z": z.copy()
        })

    return {
    "table": table,
    "z": z,
    "steps": steps
    }



def Big_M(table,z,M=1e6):
    steps=[]

    art_cols=[j for j in range(len(z)-1) if z[j]>=M]

    # Eliminate the M from the a(i)

    for col in art_cols:
        for i in range(len(table)):
            if abs(table[i][col])==1:
                nz=z[col]
                for j in range(len(z)):
                    z[j]-=nz*table[i][j]
                break


    while not all(x >= -1e-9 for x in z[:-1]):
        pivot_col = z[:-1].index(min(z[:-1]))
        ratios = []
        for row in table:
            if row[pivot_col] > 1e-9 :
                ratios.append(row[-1] / row[pivot_col])
            else:
                ratios.append(float("inf"))
    
        min_ratio = min(ratios)
        if min_ratio == float("inf"):
            return {"status": "unbounded", "steps": steps}
    
        ratios_send=[]
        for r in ratios:
            if r == float("inf"):
                ratios_send.append(None)
            else:
                ratios_send.append(r)
    
        pivot_row = ratios.index(min_ratio)
        pivot_el = table[pivot_row][pivot_col]
    
        before_table = [r.copy() for r in table]
        before_z = z.copy()
    
        for i in range(len(table[pivot_row])):
            table[pivot_row][i] /= pivot_el
    
        for i in range(len(table)):
            if i != pivot_row:
                n = table[i][pivot_col]
                for j in range(len(table[i])):
                    table[i][j] -= n * table[pivot_row][j]
    
        nz = z[pivot_col]
        for i in range(len(z)):
            z[i] -= nz * table[pivot_row][i]
    
        steps.append({
            "pivot_row": pivot_row,
            "pivot_col": pivot_col,
            "pivot_el": pivot_el,
            "ratios":ratios_send,
            "before":before_table,
            "before_z":before_z,
            "table": [r.copy() for r in table],
            "z": z.copy()
        })
    return {
    "table": table,
    "z": z,
    "steps": steps
    }


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/solve", methods=["POST"])
def solve():
    try:
        data = request.get_json(silent=True)
        if not data:
            return jsonify({"error": "Invalid or missing JSON body"}), 400

        method = data.get("method")
        products = data.get("products", [])
        profits = data.get("profits", {})
        constraints = data.get("constraints", [])

        objective = []
        for p in products:
            key = p["name"] if isinstance(p, dict) else p
            objective.append(float(profits.get(key) or 0))

        rows_coeffs = []
        rhs = []
        signs=[]
        for c in constraints:
            coeffs = c.get("coeffs", {})
            signs.append(c.get("sign","<="))
            row = []
            for p in products:
                row.append(float(coeffs.get(p) or 0))
            rows_coeffs.append(row)
            rhs.append(float(c.get("limit") or 0))

        m = len(rows_coeffs)

        # Build z row
        z = []
        for c in objective:
            z.append(-c)
        for j in range(m):
            z.append(0.0)
        z.append(0.0)

        result = None
        if method == "Simplex":
            table = []
            for i in range(m):
                slack = []
                for j in range(m):
                    if i == j:
                        slack.append(1.0)
                    else:
                        slack.append(0.0)
                table.append(rows_coeffs[i] + slack + [rhs[i]])
            result = simplex(table, z)

        elif method == "Big M":
            slack = 0
            artf = 0
            row = []
            for sign in signs:
                if sign == "<=":
                    row.append((slack, 1.0, None))
                    slack += 1
                elif sign == ">=":
                    row.append((slack, -1.0, artf))
                    artf += 1
                    slack += 1
                else:
                    row.append((None, 0.0, artf))
                    artf += 1

            table = []
            for i in range(m):
                s_idx, sur, artf_idx = row[i]
                sl = []
                for j in range(slack):
                    if j == s_idx:
                        sl.append(sur)
                    else:
                        sl.append(0.0)
                art = []
                for j in range(artf):
                    if j == artf_idx:
                        art.append(1.0)
                    else:
                        art.append(0.0)
                table.append(rows_coeffs[i] + sl + art + [rhs[i]])

            z = []
            M = 1e6
            for c in objective:
                z.append(-c)
            for j in range(slack):
                z.append(0.0)
            for j in range(artf):
                z.append(M)
            z.append(0.0)
            result = Big_M(table, z, M)

        return jsonify(result)


    except Exception as e:
        print("ERROR:", e)
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, port=3000)