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



def Big_M(table,z,M=1e9):
    steps=[]

    art_cols=[i for i in range(len(z)-1) if z[i]>=M]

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
        
        for col in art_cols:
            col_vals = [row[col] for row in table]
            if col_vals.count(1.0) == 1 and col_vals.count(0.0) == len(table) - 1:
                row_idx = col_vals.index(1.0)
                if table[row_idx][-1] > 1e-6:
                    return {"status": "infeasible", "table": table, "z": z, "steps": steps}
    return {
    "table": table,
    "z": z,
    "steps": steps
    }



def Two_phase(table,z):
    # Find artfs columns
    artf_cols=[]
    for i in range(len(z)-1):
        if z[i] >0:
            artf_cols.append(i)
    # phase 1
    w=[]
    for i in range(len(z)):
        if i in artf_cols:
            w.append(1.0)
        else: 
            w.append(0.0)

    for col in artf_cols:
        for i in range(len(table)):
            if abs(table[i][col])==1:
                nw=w[col]
                for j in range(len(z)):
                    w[j]-=nw*table[i][j]
                break

    p1=simplex(table,w)
    if "status" in p1: # infeasble 
        return p1
    if abs(p1["z"][-1]) > 1e-6: # hanlde float round
        return {
            "status": "infeasible", # infeasble
            "table": p1["table"],
            "z": p1["z"],
            "steps": p1["steps"],
            "phase1": p1["steps"],
            "phase2": []
        }
    # phase 2
    # remove artfs from the table
    p2_table=[]
    for r in p1["table"]:
        new_r=[]
        for i in range(len(r)):
            if i not in artf_cols:
                new_r.append(r[i])
        p2_table.append(new_r)

    p2_z=[]
    for j in range(len(z)):
        if j not in artf_cols:
            p2_z.append(z[j])

    # make basic cols in z 0
    for c in range(len(p2_z)-1):
        idx=-1
        for r in range(len(p2_table)):
            if p2_table[r][c]!=0 and idx==-1: # basic cols must 1 or 0 in the table rows
                idx=r
            elif p2_table[r][c] != 0:
                idx = -1
                break
        if idx!=-1 and p2_z[c]!=0:
            nz=p2_z[c]
            for j in range(len(p2_z)):
                p2_z[j] -= nz * p2_table[idx][j]

    p2=simplex(p2_table,p2_z)
    if "status" in p2:
        return p2

    return {
        "table": p2["table"],
        "z": p2["z"],
        "steps": p2["steps"],
        "phase1": p1["steps"],
        "phase2": p2["steps"]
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
            M = 1e9
            if max(abs(i) for i in objective)>=M :
                return jsonify({
                    "error": "Profits are too large for Big M. Use II Phase instead."
                }), 400
            for c in objective:
                z.append(-c)
            for j in range(slack):
                z.append(0.0)
            for j in range(artf):
                z.append(M)
            z.append(0.0)
            result = Big_M(table, z, M)
        elif method == "II Phase":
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
            for c in objective:
                z.append(-c)
            for j in range(slack):
                z.append(0.0)
            for j in range(artf):
                z.append(1.0)
            z.append(0.0)
            result=Two_phase(table,z)

        return jsonify(result)


    except Exception as e:
        print("ERROR:", e)
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, port=3000)