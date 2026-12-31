import sys

file_path = "../../../src/compgeom/mesh/surface/repair/manifold.py"

with open(file_path, "r") as f:
    content = f.read()

old_str = """def _tri_tri_coplanar_intersect(v1, v2, normal, epsilon):
    \"\"\"2D intersection check for coplanar triangles.\"\"\"
    # Find dominant axis for projection to 2D
    abs_n = [abs(x) for x in normal]
    if abs_n[0] > abs_n[1] and abs_n[0] > abs_n[2]:
        p1 = [(p[1], p[2]) for p in v1]
        p2 = [(p[1], p[2]) for p in v2]
    elif abs_n[1] > abs_n[2]:
        p1 = [(p[0], p[2]) for p in v1]
        p2 = [(p[0], p[2]) for p in v2]
    else:
        p1 = [(p[0], p[1]) for p in v1]
        p2 = [(p[0], p[1]) for p in v2]

    # Check if any vertex of one triangle is inside the other
    from compgeom.kernel.triangle import Triangle2D, Point2D
    t1 = Triangle2D(Point2D(*p1[0]), Point2D(*p1[1]), Point2D(*p1[2]))
    t2 = Triangle2D(Point2D(*p2[0]), Point2D(*p2[1]), Point2D(*p2[2]))

    for p in p1:
        if t2.contains_point(Point2D(*p)):
            return True
    for p in p2:
        if t1.contains_point(Point2D(*p)):
            return True

    # Check if any edges intersect
    def edge_intersect(a, b, c, d):
        def ccw(A, B, C):
            val = (B[1] - A[1]) * (C[0] - B[0]) - (B[0] - A[0]) * (C[1] - B[1])
            if abs(val) < epsilon: return 0
            return 1 if val > 0 else -1
            
        return ccw(a, b, c) != ccw(a, b, d) and ccw(c, d, a) != ccw(c, d, b)

    for i in range(3):
        for j in range(3):
            if edge_intersect(p1[i], p1[(i + 1) % 3], p2[j], p2[(j + 1) % 3]):
                return True
                
    return False"""

new_str = """def _tri_tri_coplanar_intersect(v1, v2, normal, epsilon):
    \"\"\"2D intersection check for coplanar triangles using PANG2 algorithm.\"\"\"
    # Find dominant axis for projection to 2D
    abs_n = [abs(x) for x in normal]
    if abs_n[0] > abs_n[1] and abs_n[0] > abs_n[2]:
        p1 = [(p[1], p[2]) for p in v1]
        p2 = [(p[1], p[2]) for p in v2]
    elif abs_n[1] > abs_n[2]:
        p1 = [(p[0], p[2]) for p in v1]
        p2 = [(p[0], p[2]) for p in v2]
    else:
        p1 = [(p[0], p[1]) for p in v1]
        p2 = [(p[0], p[1]) for p in v2]

    def check_mapped(triA, triB):
        v0, va, vb = triA[0], triA[1], triA[2]
        dx1, dy1 = va[0] - v0[0], va[1] - v0[1]
        dx2, dy2 = vb[0] - v0[0], vb[1] - v0[1]
        
        det = dx1 * dy2 - dy1 * dx2
        if abs(det) < epsilon:
            return False
            
        inv_det = 1.0 / det
        A00, A01 = dy2 * inv_det, -dx2 * inv_det
        A10, A11 = -dy1 * inv_det, dx1 * inv_det
        
        X = []
        for u in triB:
            dux, duy = u[0] - v0[0], u[1] - v0[1]
            X.append((A00 * dux + A01 * duy, A10 * dux + A11 * duy))
            
        def sign(p_val):
            return 1 if p_val >= -epsilon else 0
            
        for line_idx in range(3):
            p_vals = []
            q_vals = []
            for x, y in X:
                if line_idx == 0:
                    p_vals.append(y)
                    q_vals.append(x)
                elif line_idx == 1:
                    p_vals.append(x)
                    q_vals.append(y)
                else:
                    p_vals.append(1.0 - x - y)
                    q_vals.append((1.0 - x + y) / 2.0)
                    
            if all(sign(p) == 0 for p in p_vals):
                return False
                
            for i in range(3):
                j = (i + 1) % 3
                if sign(p_vals[i]) != sign(p_vals[j]):
                    denom = p_vals[j] - p_vals[i]
                    if abs(denom) > 1e-12:
                        q_int = (p_vals[j] * q_vals[i] - p_vals[i] * q_vals[j]) / denom
                        if -epsilon <= q_int <= 1.0 + epsilon:
                            return True
                            
        if sign(X[0][1]) == 1 and sign(X[0][0]) == 1 and sign(1.0 - X[0][0] - X[0][1]) == 1:
            return True
            
        return None

    res = check_mapped(p2, p1)
    if res is not None:
        return res
        
    res = check_mapped(p1, p2)
    if res is not None:
        return res
        
    return False"""

if old_str in content:
    content = content.replace(old_str, new_str)
    with open(file_path, "w") as f:
        f.write(content)
    print("Replaced successfully.")
else:
    print("Old string not found.")
