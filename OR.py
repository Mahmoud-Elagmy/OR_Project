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
            if isinstance(p, dict):
                key = p.get("name")
            else:
                key = p

            val = profits.get(key, 0)
            if val == "" or val is None:
                val = 0
            objective.append(float(val))

        A = []
        b = []
        for c in constraints:
            coeffs = c.get("coeffs", {})
            row = []
            for p in products:
                val = coeffs.get(p, 0)
                if val == "" or val is None:
                    val = 0
                row.append(float(val))
            A.append(row)

            limit = c.get("limit", 0)
            if limit == "" or limit is None:
                limit = 0
            b.append(float(limit))

        m = len(A)
        if m == 0:
            return jsonify({"error": "No constraints"}), 400

        table = []
        for i in range(m):
            slack = []
            for j in range(m):
                if i == j:
                    slack.append(1.0)
                else:
                    slack.append(0.0)
            table.append(A[i] + slack + [b[i]])

        # Build z row
        z = []
        for c in objective:
            z.append(-c)
        for j in range(m):
            z.append(0.0)
        z.append(0.0)

        result = simplex(table, z)
        return jsonify(result)

    except Exception as e:
        print("ERROR:", e)
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, port=3000)