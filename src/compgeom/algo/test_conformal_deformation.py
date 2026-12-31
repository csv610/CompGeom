
import numpy as np
from .conformal_mesh_deformation import ConformalMeshDeformer

def test_conformal_deformation_grid():
    # Generate a 5x5 grid mesh
    nx, ny = 5, 5
    x = np.linspace(0, 1, nx)
    y = np.linspace(0, 1, ny)
    X, Y = np.meshgrid(x, y)
    verts = np.stack([X.flatten(), Y.flatten(), np.zeros(nx*ny)], axis=1)
    
    faces = []
    for i in range(ny-1):
        for j in range(nx-1):
            idx = i*nx + j
            faces.append([idx, idx+1, idx+nx])
            faces.append([idx+1, idx+nx+1, idx+nx])
    faces = np.array(faces)
    
    deformer = ConformalMeshDeformer(verts, faces)
    
    # Fix the bottom edge (first row)
    handles = list(range(nx))
    targets = [verts[j] for j in range(nx)]
    
    # Move the top-right corner significantly
    tr_idx = nx*ny - 1
    handles.append(tr_idx)
    targets.append(verts[tr_idx] + np.array([0.5, 0.5, 1.0]))
    
    new_verts = deformer.deform(handles, np.array(targets), alpha_inv=0.01, gamma=1000.0, max_steps=10)
    
    # Check that bottom vertices stayed roughly in place
    assert np.allclose(new_verts[:nx], verts[:nx], atol=0.2)
        
    # Check that top-right vertex reached the target
    assert np.allclose(new_verts[tr_idx], targets[-1], atol=0.2)

def test_conformal_deformation_mobius():
    # A true Möbius transformation should be recovered perfectly with small alpha_inv
    verts = np.array([
        [1.0, 0.0, 0.0],
        [2.0, 0.0, 0.0],
        [1.0, 1.0, 0.0],
        [2.0, 1.0, 0.0]
    ])
    faces = np.array([[0, 1, 2], [1, 3, 2]])
    
    deformer = ConformalMeshDeformer(verts, faces)
    
    # All vertices as handles
    # Apply a rotation and scale (global similarity is a Möbius transformation)
    angle = np.pi / 4
    rot = np.array([
        [np.cos(angle), -np.sin(angle), 0],
        [np.sin(angle), np.cos(angle), 0],
        [0, 0, 1]
    ])
    targets = (verts @ rot.T) * 2.0
    
    handles = [0, 1, 2, 3]
    new_verts = deformer.deform(handles, targets, alpha_inv=0.0, gamma=1e6)
    
    # For a global similarity, it should match perfectly
    assert np.allclose(new_verts, targets, atol=1e-3)
