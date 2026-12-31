
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import eigsh
from typing import List, Tuple, Optional

class KillingVectorFieldDetector:
    """
    Implements Killing Vector Fields for detecting primitive shapes from a triangle mesh.
    Based on "Intrinsic Part Discovery via Killing Vector Fields" by Solomon et al.
    """

    def __init__(self, vertices: np.ndarray, faces: np.ndarray):
        """
        Initialize with a mesh.
        :param vertices: Nx3 array of vertex positions.
        :param faces: Mx3 array of vertex indices for each triangle.
        """
        # Normalize mesh to unit bounding box to avoid scaling issues
        self.vertices = vertices.copy()
        v_min = np.min(self.vertices, axis=0)
        v_max = np.max(self.vertices, axis=0)
        scale = np.max(v_max - v_min) + 1e-12
        self.vertices = (self.vertices - v_min) / scale

        self.faces = faces
        self.n_verts = vertices.shape[0]
        self.n_faces = faces.shape[0]

        # Precompute geometric quantities
        self._compute_face_geometry()
        self._compute_vertex_normals()
        self._compute_vertex_bases()

    def _compute_face_geometry(self):
        """Compute face normals, areas, and basis vectors for each face."""
        v0 = self.vertices[self.faces[:, 0]]
        v1 = self.vertices[self.faces[:, 1]]
        v2 = self.vertices[self.faces[:, 2]]

        e0 = v1 - v0
        e1 = v2 - v0
        
        # Face normals
        normals = np.cross(e0, e1)
        lengths = np.linalg.norm(normals, axis=1)
        self.face_areas = 0.5 * lengths
        self.face_normals = normals / (lengths[:, np.newaxis] + 1e-12)

        # Face basis (two orthonormal vectors in the face plane)
        u = e0 / (np.linalg.norm(e0, axis=1)[:, np.newaxis] + 1e-12)
        w = np.cross(self.face_normals, u)
        self.face_bases = np.stack([u, w], axis=2) # Mx3x2

        # Gradient of barycentric coordinates on each face
        grad_phi = []
        for i in range(3):
            vj = self.vertices[self.faces[:, (i + 1) % 3]]
            vk = self.vertices[self.faces[:, (i + 2) % 3]]
            edge = vk - vj
            gp = np.cross(self.face_normals, edge) / (2.0 * self.face_areas[:, np.newaxis] + 1e-12)
            grad_phi.append(gp)
        self.face_grad_phi = np.stack(grad_phi, axis=1) # Mx3x3

    def _compute_vertex_normals(self):
        """Compute area-weighted vertex normals."""
        v_normals = np.zeros((self.n_verts, 3))
        for i in range(3):
            np.add.at(v_normals, self.faces[:, i], self.face_normals * self.face_areas[:, np.newaxis])
        
        lengths = np.linalg.norm(v_normals, axis=1)
        self.vertex_normals = v_normals / (lengths[:, np.newaxis] + 1e-12)

    def _compute_vertex_bases(self):
        """Compute orthonormal basis for the tangent plane at each vertex."""
        u = np.zeros((self.n_verts, 3))
        u[:, 0] = 1.0
        u[:, 1] = 0.5
        
        # Project and normalize
        u -= self.vertex_normals * np.sum(u * self.vertex_normals, axis=1)[:, np.newaxis]
        u /= (np.linalg.norm(u, axis=1)[:, np.newaxis] + 1e-12)
        
        w = np.cross(self.vertex_normals, u)
        self.vertex_bases = np.stack([u, w], axis=2) # Nx3x2

    def construct_killing_laplacian(self):
        """
        Construct the discrete Killing Laplacian matrix L_K using vectorized operations.
        """
        f_verts = self.faces # Mx3
        B_f = self.face_bases # Mx3x2
        grad_phi = self.face_grad_phi # Mx3x3
        
        # Compute g_f for all vertices in all faces: Mx3x2
        g_f = np.einsum('mji,mkj->mki', B_f, grad_phi)
        
        # Compute J for all vertices in all faces: Mx3x2x2
        V_bases_f = self.vertex_bases[f_verts] # Mx3x3x2
        J = np.zeros((self.n_faces, 3, 2, 2))
        for i in range(3):
            J[:, i] = np.einsum('mji,mjk->mik', B_f, V_bases_f[:, i])

        # Build M_f components
        M_f_comp = np.zeros((self.n_faces, 3, 3, 2)) # Mx3faces x 3rows x 2comps
        for i in range(3):
            Ji = J[:, i] # Mx2x2
            gi = g_f[:, i] # Mx2
            
            M_f_comp[:, i, 0, 0] = Ji[:, 0, 0] * gi[:, 0]
            M_f_comp[:, i, 0, 1] = Ji[:, 0, 1] * gi[:, 0]
            
            M_f_comp[:, i, 1, 0] = Ji[:, 1, 0] * gi[:, 1]
            M_f_comp[:, i, 1, 1] = Ji[:, 1, 1] * gi[:, 1]
            
            M_f_comp[:, i, 2, 0] = 0.5 * (Ji[:, 0, 0] * gi[:, 1] + gi[:, 0] * Ji[:, 1, 0]) * np.sqrt(2)
            M_f_comp[:, i, 2, 1] = 0.5 * (Ji[:, 0, 1] * gi[:, 1] + gi[:, 0] * Ji[:, 1, 1]) * np.sqrt(2)

        # Flatten M_f to Mx3x6
        M_f = M_f_comp.transpose(0, 2, 1, 3).reshape(self.n_faces, 3, 6)
        
        # Q_f = area * M_f^T @ M_f  (Mx6x6)
        Q_f = self.face_areas[:, np.newaxis, np.newaxis] * np.einsum('mji,mjk->mik', M_f, M_f)
        
        # Assembly
        row_indices = []
        col_indices = []
        data_values = []
        for i in range(3):
            for j in range(3):
                for r_off in range(2):
                    for c_off in range(2):
                        row_indices.append(2 * self.faces[:, i] + r_off)
                        col_indices.append(2 * self.faces[:, j] + c_off)
                        data_values.append(Q_f[:, 2*i + r_off, 2*j + c_off])
        
        rows = np.concatenate(row_indices)
        cols = np.concatenate(col_indices)
        data = np.concatenate(data_values)
        
        self.L_K = sparse.csr_matrix((data, (rows, cols)), shape=(2*self.n_verts, 2*self.n_verts))
        self.L_K = 0.5 * (self.L_K + self.L_K.T)
        self._M_f_cached = M_f # Cache for local energy calculations

    def detect_primitive_regions(self, n_fields: int = 10) -> Tuple[np.ndarray, np.ndarray]:
        """
        Detect primitive regions by analyzing local Killing energy.
        """
        vals, vecs = self.find_killing_vector_fields(n_fields)
        face_energies = np.zeros((self.n_faces, n_fields))
        
        for k in range(n_fields):
            x = vecs[:, k]
            x_f = x[np.stack([2*self.faces[:, 0], 2*self.faces[:, 0]+1,
                             2*self.faces[:, 1], 2*self.faces[:, 1]+1,
                             2*self.faces[:, 2], 2*self.faces[:, 2]+1], axis=1)]
            
            grad_x = np.einsum('mij,mj->mi', self._M_f_cached, x_f)
            face_energies[:, k] = self.face_areas * np.sum(grad_x**2, axis=1)
            face_energies[:, k] /= (self.face_areas + 1e-12)

        return face_energies, vals

    def classify_mesh_primitive(self, threshold: float = 0.05) -> str:
        """
        Classify the entire mesh as a primitive based on the number of near-zero eigenvalues.
        """
        vals, _ = self.find_killing_vector_fields(n_fields=5)
        n_zeros = np.sum(vals < threshold)
        
        if n_zeros >= 3:
            return "Sphere or Plane"
        elif n_zeros == 2:
            return "Cylinder"
        elif n_zeros == 1:
            return "Surface of Revolution (Cone/Torus/etc.)"
        else:
            return "Generic / No continuous symmetry"

    def segment_by_symmetry(self, n_clusters: int = 5) -> np.ndarray:
        """
        Segment the mesh into regions with similar symmetry properties using a simple K-Means.
        """
        face_energies, _ = self.detect_primitive_regions(n_fields=10)
        features = np.log(face_energies + 1e-10)
        
        n_faces = features.shape[0]
        indices = np.random.choice(n_faces, n_clusters, replace=False)
        centroids = features[indices]
        
        labels = np.zeros(n_faces, dtype=int)
        for _ in range(20):
            dists = np.linalg.norm(features[:, np.newaxis, :] - centroids[np.newaxis, :, :], axis=2)
            new_labels = np.argmin(dists, axis=1)
            
            if np.array_equal(labels, new_labels):
                break
            labels = new_labels
            
            for c in range(n_clusters):
                mask = (labels == c)
                if np.any(mask):
                    centroids[c] = np.mean(features[mask], axis=0)
        
        return labels

    def construct_mass_matrix(self):
        """Construct a diagonal mass matrix (Voronoi areas)."""
        vertex_areas = np.zeros(self.n_verts)
        for i in range(3):
            np.add.at(vertex_areas, self.faces[:, i], self.face_areas / 3.0)
        
        mass_data = np.repeat(vertex_areas, 2) + 1e-12
        self.M = sparse.diags(mass_data)

    def find_killing_vector_fields(self, n_fields: int = 10) -> Tuple[np.ndarray, np.ndarray]:
        """
        Find the lowest eigenvalue vector fields.
        """
        self.construct_killing_laplacian()
        self.construct_mass_matrix()
        vals, vecs = eigsh(self.L_K, k=n_fields, M=self.M, which='LM', sigma=-1e-5, maxiter=10000)
        return vals, vecs

    def get_3d_vector_field(self, x: np.ndarray) -> np.ndarray:
        """Convert a 2D-component tangent vector field to 3D."""
        x = x.reshape(-1, 2)
        v_3d = np.einsum('nij,nj->ni', self.vertex_bases, x)
        return v_3d

