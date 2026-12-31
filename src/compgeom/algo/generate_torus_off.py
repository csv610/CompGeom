
import numpy as np

def generate_n_holed_torus(n_holes: int = 1, R: float = 1.0, r: float = 0.3, resolution: int = 24):
    """
    Generates a manifold mesh of an N-holed torus.
    """
    all_vertices = []
    all_faces = []
    
    # Distance between centers
    spacing = 2.2 * R
    
    for h in range(n_holes):
        v_offset = len(all_vertices)
        center_x = h * spacing
        
        # Generate vertices
        u = np.linspace(0, 2 * np.pi, resolution, endpoint=False)
        v = np.linspace(0, 2 * np.pi, resolution, endpoint=False)
        uu, vv = np.meshgrid(u, v)
        
        x = (R + r * np.cos(vv)) * np.cos(uu) + center_x
        y = (R + r * np.cos(vv)) * np.sin(uu)
        z = r * np.sin(vv)
        
        verts = np.stack([x.flatten(), y.flatten(), z.flatten()], axis=1)
        all_vertices.extend(verts)
        
        # Generate faces
        for j in range(resolution):
            for i in range(resolution):
                v1 = v_offset + j * resolution + i
                v2 = v_offset + j * resolution + (i + 1) % resolution
                v3 = v_offset + ((j + 1) % resolution) * resolution + i
                v4 = v_offset + ((j + 1) % resolution) * resolution + (i + 1) % resolution
                
                # Consistent CCW orientation
                all_faces.append([v1, v2, v3])
                all_faces.append([v2, v4, v3])

    # Bridge tori if n_holes > 1
    final_faces = list(all_faces)
    if n_holes > 1:
        for h in range(n_holes - 1):
            idx_u0 = 0
            idx_upi = resolution // 2
            v_start_h = h * (resolution**2)
            v_start_h_next = (h + 1) * (resolution**2)
            for j in range(resolution):
                p1 = v_start_h + j * resolution + idx_u0
                p2 = v_start_h + ((j + 1) % resolution) * resolution + idx_u0
                q1 = v_start_h_next + j * resolution + idx_upi
                q2 = v_start_h_next + ((j + 1) % resolution) * resolution + idx_upi
                final_faces.append([p1, q1, p2])
                final_faces.append([q1, q2, p2])

    return np.array(all_vertices), np.array(final_faces)

def export_off(vertices, faces):
    """
    Returns the mesh content in OFF format as a string.
    """
    n_verts = len(vertices)
    n_faces = len(faces)
    n_edges = 0 # Not required by most OFF parsers
    
    lines = ["OFF", f"{n_verts} {n_faces} {n_edges}"]
    
    # Vertices: x y z
    for v in vertices:
        lines.append(f"{v[0]:.6f} {v[1]:.6f} {v[2]:.6f}")
        
    # Faces: N_verts v1 v2 v3 ...
    for f in faces:
        lines.append(f"3 {f[0]} {f[1]} {f[2]}")
        
    return "\n".join(lines)

if __name__ == "__main__":
    # Generate 1-holed torus
    verts, faces = generate_n_holed_torus(n_holes=1, resolution=16)
    off_data = export_off(verts, faces)
    
    # Print the first few lines and last few lines for brevity
    off_lines = off_data.split('\n')
    print("\n--- FIRST 15 LINES OF OFF ---")
    print("\n".join(off_lines[:15]))
    print("...")
    print("\n--- LAST 5 LINES OF OFF ---")
    print("\n".join(off_lines[-5:]))
    
    # Save to file
    with open("torus_1_hole.off", "w") as f:
        f.write(off_data)
    print(f"\nSuccessfully saved to torus_1_hole.off ({len(verts)} vertices, {len(faces)} faces)")
