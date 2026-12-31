
import numpy as np
from compgeom.algo.killing_vector_fields import KillingVectorFieldDetector

def create_plane_mesh(u_steps=10, v_steps=10):
    """Generate a simple plane mesh."""
    u = np.linspace(0, 1, u_steps)
    v = np.linspace(0, 1, v_steps)
    vertices = []
    for vi in v:
        for ui in u:
            vertices.append([ui, vi, 0])
    vertices = np.array(vertices)
    faces = []
    for j in range(v_steps - 1):
        for i in range(u_steps - 1):
            v1 = j * u_steps + i
            v2 = j * u_steps + i + 1
            v3 = (j + 1) * u_steps + i
            v4 = (j + 1) * u_steps + i + 1
            faces.append([v1, v2, v3])
            faces.append([v2, v4, v3])
    return vertices, np.array(faces)

def create_cylinder_mesh(u_steps=20, h_steps=10):
    """Generate a simple cylinder mesh."""
    vertices = []
    for j in range(h_steps):
        z = j / (h_steps - 1)
        for i in range(u_steps):
            u = i * 2 * np.pi / u_steps
            x = np.cos(u)
            y = np.sin(u)
            vertices.append([x, y, z])
            
    vertices = np.array(vertices)
    faces = []
    for j in range(h_steps - 1):
        for i in range(u_steps):
            v1 = j * u_steps + i
            v2 = j * u_steps + (i + 1) % u_steps
            v3 = (j + 1) * u_steps + i
            v4 = (j + 1) * u_steps + (i + 1) % u_steps
            faces.append([v1, v2, v3])
            faces.append([v2, v4, v3])
            
    return vertices, np.array(faces)

def test_killing_vector_fields():
    print("Generating cylinder mesh...")
    vertices, faces = create_cylinder_mesh()
    print(f"Mesh created with {len(vertices)} vertices and {len(faces)} faces.")

    detector = KillingVectorFieldDetector(vertices, faces)
    detector.construct_killing_laplacian()

    print("\nComputing KVFs...")
    vals, vecs = detector.find_killing_vector_fields(n_fields=5)
    print(f"First 5 eigenvalues: {vals}")
    
    print("\nDetecting primitives...")
    classification = detector.classify_mesh_primitive()
    print(f"Mesh classification: {classification}")
    
    print("\nSegmenting mesh...")
    labels = detector.segment_by_symmetry(n_clusters=3)
    print(f"Segmented into {len(np.unique(labels))} unique clusters.")
    
    print("\nVerification complete!")

if __name__ == "__main__":
    test_killing_vector_fields()
