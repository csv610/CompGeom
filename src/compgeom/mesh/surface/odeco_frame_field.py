"""
3D Anisotropic Frame Fields using Odeco Tensors (SIGGRAPH 2025).
Zhu et al., "Designing 3D Anisotropic Frame Fields with Odeco Tensors", 2025.
"""

from __future__ import annotations
import numpy as np
import math
from typing import List, Tuple, Optional

from compgeom.mesh.volume.tetmesh.tetmesh import TetMesh

class OdecoTensor:
    """
    Stores an orthogonal frame and three stretches.

    ``to_matrix`` is a symmetric matrix proxy for this data. It is not the
    higher-order symmetric Odeco tensor representation used in the cited
    SIGGRAPH method.
    """
    def __init__(self, axes: np.ndarray, stretching: np.ndarray):
        """
        Args:
            axes: (3, 3) orthonormal matrix representing frame directions.
            stretching: (3,) array of magnitudes.
        """
        self.axes = axes # [u, v, w]
        self.stretching = stretching # [s1, s2, s3]

    def to_matrix(self) -> np.ndarray:
        """Converts the frame to a symmetric matrix representation."""
        # M = sum s_i * (u_i * u_i^T)
        M = np.zeros((3, 3))
        for i in range(3):
            u = self.axes[:, i]
            M += self.stretching[i] * np.outer(u, u)
        return M

class OdecoFrameField:
    """
    Manages a volumetric frame field on a tetrahedral mesh using Odeco tensors.
    """
    def __init__(self, mesh: TetMesh):
        self.mesh = mesh
        self.num_tets = len(mesh.cells)
        # One Odeco tensor per tetrahedron
        self.frames: List[OdecoTensor] = []
        self._fixed_tets: set[int] = set()
        self._initialize_isotropic()

    def _initialize_isotropic(self):
        """Initializes all frames to identity (isotropic)."""
        self.frames = [OdecoTensor(np.eye(3), np.ones(3)) for _ in range(self.num_tets)]

    def align_to_boundary(self, boundary_normals: np.ndarray, face_indices: np.ndarray):
        """
        Aligns the frame field to the boundary normals of the volume.
        This is the primary step in SIGGRAPH 2025 Odeco design.
        """
        normals = np.asarray(boundary_normals, dtype=float)
        indices = np.asarray(face_indices, dtype=int)
        if normals.shape != (len(indices), 3):
            raise ValueError("boundary_normals must have shape (len(face_indices), 3)")
        for tet_idx, normal in zip(indices, normals):
            if tet_idx < 0 or tet_idx >= self.num_tets:
                raise IndexError(f"tetrahedron index {tet_idx} is out of range")
            length = np.linalg.norm(normal)
            if length == 0:
                raise ValueError("boundary normals must be nonzero")
            n = normal / length
            seed = np.eye(3)[np.argmin(np.abs(n))]
            tangent = seed - np.dot(seed, n) * n
            tangent /= np.linalg.norm(tangent)
            bitangent = np.cross(n, tangent)
            self.frames[tet_idx].axes = np.column_stack((n, tangent, bitangent))
            self._fixed_tets.add(int(tet_idx))

    def solve_smoothness(self, iterations: int = 10):
        """
        Smooths frames over face-adjacent tetrahedra by local averaging.

        Boundary-aligned tetrahedra are held fixed. This is a simple
        prototype smoother, not the constrained optimization method from the
        SIGGRAPH paper.
        """
        if iterations < 0:
            raise ValueError("iterations must be nonnegative")
        neighbors = [set() for _ in range(self.num_tets)]
        face_owners: dict[tuple[int, ...], list[int]] = {}
        for tet_idx, cell in enumerate(self.mesh.cells):
            vertices = tuple(cell.v_indices if hasattr(cell, "v_indices") else cell)
            if len(vertices) != 4:
                raise ValueError("OdecoFrameField requires tetrahedral cells")
            for omitted in range(4):
                face = tuple(sorted(vertices[:omitted] + vertices[omitted + 1:]))
                face_owners.setdefault(face, []).append(tet_idx)
        for owners in face_owners.values():
            if len(owners) == 2:
                a, b = owners
                neighbors[a].add(b)
                neighbors[b].add(a)

        for _ in range(iterations):
            updated = []
            for tet_idx, frame in enumerate(self.frames):
                if tet_idx in self._fixed_tets or not neighbors[tet_idx]:
                    updated.append(OdecoTensor(frame.axes.copy(), frame.stretching.copy()))
                    continue
                axes_sum = frame.axes.copy()
                stretch_sum = frame.stretching.copy()
                for neighbor_idx in neighbors[tet_idx]:
                    other = self.frames[neighbor_idx]
                    aligned = other.axes.copy()
                    for axis in range(3):
                        if np.dot(aligned[:, axis], frame.axes[:, axis]) < 0:
                            aligned[:, axis] *= -1
                    axes_sum += aligned
                    stretch_sum += other.stretching
                u, _, vt = np.linalg.svd(axes_sum)
                axes = u @ vt
                if np.linalg.det(axes) < 0:
                    u[:, -1] *= -1
                    axes = u @ vt
                count = len(neighbors[tet_idx]) + 1
                updated.append(OdecoTensor(axes, stretch_sum / count))
            self.frames = updated

    def get_anisotropy(self, tet_idx: int) -> float:
        """Returns the anisotropy ratio (max stretching / min stretching)."""
        s = self.frames[tet_idx].stretching
        return np.max(s) / (np.min(s) + 1e-12)
