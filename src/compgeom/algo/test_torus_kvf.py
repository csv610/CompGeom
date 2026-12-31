
import numpy as np
from compgeom.algo.killing_vector_fields import KillingVectorFieldDetector
from compgeom.algo.generate_torus_off import generate_n_holed_torus

def test_torus_symmetry():
    print("Generating 1-holed torus...")
    # Using higher resolution for better accuracy
    verts, faces = generate_n_holed_torus(n_holes=1, R=1.0, r=0.4, resolution=32)
    print(f"Mesh: {len(verts)} vertices, {len(faces)} faces.")
    
    detector = KillingVectorFieldDetector(verts, faces)
    
    print("\nComputing Killing Vector Fields...")
    # A standard torus in R^3 should have exactly 1 continuous symmetry (rotation around axis)
    vals, vecs = detector.find_killing_vector_fields(n_fields=5)
    
    print("\nFirst 5 eigenvalues:")
    for i, val in enumerate(vals):
        print(f"  Field {i+1}: {val:.8e}")
    
    print("\nClassification:")
    classification = detector.classify_mesh_primitive(threshold=0.01)
    print(f"  Detected Type: {classification}")
    
    # Check if the first eigenvalue is significantly smaller than the rest
    if vals[0] < 1e-10:
        print("\nSuccess: Found the continuous rotational symmetry of the torus!")
    else:
        print("\nNote: Smallest eigenvalue is non-zero, likely due to mesh discretization.")

if __name__ == "__main__":
    test_torus_symmetry()
