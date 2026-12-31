
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import spsolve
from typing import List, Tuple, Dict, Optional

def q_mul_vec(q: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Quaternion-vector multiplication (N x 4, N x 4 -> N x 4)."""
    s1, x1, y1, z1 = q[:, 0], q[:, 1], q[:, 2], q[:, 3]
    s2, x2, y2, z2 = v[:, 0], v[:, 1], v[:, 2], v[:, 3]
    
    res = np.zeros_like(q)
    res[:, 0] = s1*s2 - x1*x2 - y1*y2 - z1*z2
    res[:, 1] = s1*x2 + x1*s2 + y1*z2 - z1*y2
    res[:, 2] = s1*y2 - x1*z2 + y1*s2 + z1*x2
    res[:, 3] = s1*z2 + x1*y2 - y1*x2 + z1*s2
    return res

def get_q_mat_L(q: np.ndarray) -> np.ndarray:
    """Get the 4x4 matrix for left-multiplication by quaternion q."""
    s, x, y, z = q
    return np.array([
        [s, -x, -y, -z],
        [x,  s, -z,  y],
        [y,  z,  s, -x],
        [z, -y,  x,  s]
    ])

def get_q_mat_R(q: np.ndarray) -> np.ndarray:
    """Get the 4x4 matrix for right-multiplication by quaternion q."""
    s, x, y, z = q
    return np.array([
        [s, -x, -y, -z],
        [x,  s,  z, -y],
        [y, -z,  s,  x],
        [z,  y, -x,  s]
    ])

class ConformalMeshDeformer:
    """
    Implements Conformal Mesh Deformations based on Vaxman et al. 2015.
    Uses vertex-based quaternionic reciprocals X_i and vertex positions w_i.
    Minimizes the "As-Möbius-As-Possible" energy via Gauss-Newton.
    """

    def __init__(self, vertices: np.ndarray, faces: np.ndarray):
        """
        Initialize with a mesh.
        :param vertices: Nx3 array of vertex positions.
        :param faces: Mx3 array of vertex indices.
        """
        self.vertices = vertices.astype(float)
        self.faces = faces
        self.n_verts = len(vertices)
        
        # Extract unique edges
        edges = set()
        for f in faces:
            for i in range(3):
                v1, v2 = f[i], f[(i+1)%3]
                edges.add(tuple(sorted((v1, v2))))
        self.edges = np.array(list(edges))
        self.n_edges = len(self.edges)
        
        # Precompute edge vectors as imaginary quaternions
        self.q_orig = np.zeros((self.n_verts, 4))
        self.q_orig[:, 1:] = self.vertices

    def deform(
        self, 
        handle_indices: List[int], 
        target_positions: np.ndarray, 
        alpha_inv: float = 0.05, 
        gamma: float = 1000.0,
        max_steps: int = 5,
        tol: float = 1e-4
    ) -> np.ndarray:
        """
        Deform the mesh to match handle targets.
        :param handle_indices: List of vertex indices to be used as handles.
        :param target_positions: Hx3 array of target positions for handles.
        :param alpha_inv: Weight for the inversion/smoothness term (X_i - X_k).
        :param gamma: Weight for the handle constraints.
        :return: New Nx3 vertex positions.
        """
        # Initial guess: current positions and identity reciprocals (scale 1, no rotation)
        w = self.vertices.copy()
        X = np.zeros((self.n_verts, 4))
        X[:, 0] = 1.0 # Real part 1
        
        # Original edge vectors as quaternions
        # e_ik = q_orig[k] - q_orig[i]
        
        for step in range(max_steps):
            # 1. Compute residuals and Jacobian
            res, J = self._build_system(w, X, handle_indices, target_positions, alpha_inv, gamma)
            
            # 2. Solve the linear system J.T @ J @ delta = -J.T @ res
            # (Gauss-Newton step)
            JT = J.transpose()
            A = JT @ J
            b = -JT @ res
            
            # Add a small damping for stability (Levenberg-Marquardt lite)
            A += 1e-6 * sparse.eye(A.shape[0])
            
            delta = spsolve(A, b)
            
            # 3. Update variables
            dw = delta[:3*self.n_verts].reshape(-1, 3)
            dX = delta[3*self.n_verts:].reshape(-1, 4)
            
            w += dw
            X += dX
            
            error = np.linalg.norm(res)
            print(f"Step {step}: error = {error:.6f}")
            
            if np.linalg.norm(delta) < tol:
                break
                
        return w

    def _build_system(self, w, X, handle_indices, target_positions, alpha_inv, gamma):
        """
        Build the residual vector and sparse Jacobian matrix.
        Variables are ordered as [w_0x, w_0y, w_0z, ..., X_0s, X_0x, X_0y, X_0z, ...]
        BUT to keep it simple and sparse-friendly, we'll use [all w's, then all X's].
        """
        n_v = self.n_verts
        n_e = self.n_edges
        n_h = len(handle_indices)
        
        # Sizes:
        # Fit residuals: 4 * n_e (quaternion residuals)
        # Reg residuals: 4 * n_e (X_i - X_k)
        # Handle residuals: 3 * n_h
        total_res = 4 * n_e + 4 * n_e + 3 * n_h
        res = np.zeros(total_res)
        
        # Jacobian entries
        rows, cols, data = [], [], []
        
        # Precompute current X q X for each edge
        i_idx = self.edges[:, 0]
        k_idx = self.edges[:, 1]
        
        # Original edge vectors (imaginary quaternions)
        dq = self.q_orig[k_idx] - self.q_orig[i_idx]
        
        # X_i * dq
        X_i = X[i_idx]
        X_k = X[k_idx]
        
        # Quat mult: X_i * dq * X_k
        X_i_dq = q_mul_vec(X_i, dq)
        X_i_dq_X_k = q_mul_vec(X_i_dq, X_k)
        
        # Current w difference (as imaginary quat)
        dw_actual = np.zeros((n_e, 4))
        dw_actual[:, 1:] = w[k_idx] - w[i_idx]
        
        # --- 1. Fit Residuals: (w_k - w_i) - X_i dq X_k ---
        fit_offset = 0
        res[fit_offset : fit_offset + 4*n_e] = (dw_actual - X_i_dq_X_k).flatten()
        
        for e in range(n_e):
            u, v = self.edges[e]
            # Jacobian wrt w_u: -1 (imaginary parts)
            for d in range(3):
                rows.append(fit_offset + 4*e + 1 + d)
                cols.append(u*3 + d)
                data.append(-1.0)
            
            # Jacobian wrt w_v: +1 (imaginary parts)
            for d in range(3):
                rows.append(fit_offset + 4*e + 1 + d)
                cols.append(v*3 + d)
                data.append(1.0)
            
            # Jacobian wrt X_u: - ( . dq X_k ) -> -R(dq X_k)
            dq_X_k = q_mul_vec(dq[e:e+1], X[v:v+1])[0]
            mat_Ru = -get_q_mat_R(dq_X_k)
            for r in range(4):
                for c in range(4):
                    rows.append(fit_offset + 4*e + r)
                    cols.append(3*n_v + u*4 + c)
                    data.append(mat_Ru[r, c])
                    
            # Jacobian wrt X_v: - ( X_u dq . ) -> -L(X_u dq)
            X_u_dq = q_mul_vec(X[u:u+1], dq[e:e+1])[0]
            mat_Lv = -get_q_mat_L(X_u_dq)
            for r in range(4):
                for c in range(4):
                    rows.append(fit_offset + 4*e + r)
                    cols.append(3*n_v + v*4 + c)
                    data.append(mat_Lv[r, c])

        # --- 2. Regularization Residuals: sqrt(alpha) * (X_u - X_v) ---
        reg_offset = 4 * n_e
        sqrt_alpha = np.sqrt(alpha_inv)
        res[reg_offset : reg_offset + 4*n_e] = (sqrt_alpha * (X[i_idx] - X[k_idx])).flatten()
        
        for e in range(n_e):
            u, v = self.edges[e]
            for d in range(4):
                rows.append(reg_offset + 4*e + d)
                cols.append(3*n_v + u*4 + d)
                data.append(sqrt_alpha)
                
                rows.append(reg_offset + 4*e + d)
                cols.append(3*n_v + v*4 + d)
                data.append(-sqrt_alpha)

        # --- 3. Handle Residuals: sqrt(gamma) * (w_i - target_i) ---
        han_offset = 8 * n_e
        sqrt_gamma = np.sqrt(gamma)
        for h_idx, v_idx in enumerate(handle_indices):
            res[han_offset + 3*h_idx : han_offset + 3*h_idx + 3] = sqrt_gamma * (w[v_idx] - target_positions[h_idx])
            for d in range(3):
                rows.append(han_offset + 3*h_idx + d)
                cols.append(v_idx*3 + d)
                data.append(sqrt_gamma)
        
        J = sparse.csr_matrix((data, (rows, cols)), shape=(total_res, 3*n_v + 4*n_v))
        return res, J

if __name__ == "__main__":
    # Simple test: deform a small grid or cube
    # Generate a small grid mesh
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
    
    # Fix the bottom edge and move the top edge
    handles = []
    targets = []
    for j in range(nx):
        # Bottom edge
        handles.append(j)
        targets.append(verts[j])
        # Top edge
        handles.append((ny-1)*nx + j)
        targets.append(verts[(ny-1)*nx + j] + np.array([0.2, 0.2, 0.5]))
        
    new_verts = deformer.deform(handles, np.array(targets), alpha_inv=0.1, gamma=1000.0)
    print("Deformation complete.")
    print("New vertices (first 5):")
    print(new_verts[:5])
