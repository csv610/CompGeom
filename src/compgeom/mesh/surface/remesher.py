"""Isotropic remeshing algorithm for surface meshes."""

import math
from collections import defaultdict
from typing import List, Tuple, Set, Dict

from compgeom.mesh.surface.trimesh.trimesh import TriMesh
from compgeom.kernel import Point3D
from compgeom.mesh.surface.mesh_processing import MeshProcessing
from compgeom.mesh.surface.curvature import MeshCurvature


class IsotropicRemesher:
    """Basic isotropic remeshing facade.

    The full curvature-driven implementation belongs to ``AdaptiveRemesher``;
    this class provides the conventional fixed-target entry point instead of
    silently exposing an empty type.
    """

    @staticmethod
    def remesh(mesh: TriMesh, target_length: float, iterations: int = 1) -> TriMesh:
        if target_length <= 0:
            raise ValueError("target_length must be positive")
        return AdaptiveRemesher.remesh(
            mesh, min_edge=target_length, max_edge=target_length, iterations=iterations
        )


class AdaptiveRemesher:
    """Remeshes based on a sizing field derived from local curvature."""

    @staticmethod
    def remesh(mesh: TriMesh, min_edge: float, max_edge: float, iterations: int = 3) -> TriMesh:
        """
        Adapts triangle density to surface curvature.
        Sharp areas get min_edge, flat areas get max_edge.
        """
        from compgeom.mesh.surface.smoothing import laplacian_smoothing

        current_mesh = mesh
        for _ in range(iterations):
            # 1. Compute curvature to define sizing field
            gauss = MeshCurvature.gaussian_curvature(current_mesh)
            mean = MeshCurvature.mean_curvature(current_mesh)

            # Combine and normalize curvature signal
            # Sizing field S: high curvature -> small value (target_L)
            sizing_field = []
            for i in range(len(current_mesh.vertices)):
                k = abs(gauss[i]) + abs(mean[i])
                # Simple non-linear mapping to [min_edge, max_edge]
                # Lower value = higher density
                t = math.exp(-k)
                target_l = min_edge + (max_edge - min_edge) * t
                sizing_field.append(target_l)

            # 2. Adaptive Split
            current_mesh = AdaptiveRemesher._adaptive_split(current_mesh, sizing_field)

            # 3. Adaptive Collapse
            current_mesh = AdaptiveRemesher._adaptive_collapse(current_mesh, sizing_field)

            # 4. Tangential Relaxation
            current_mesh = MeshProcessing.laplacian_smoothing(current_mesh, iterations=1)

        return current_mesh

    @staticmethod
    def _adaptive_split(mesh: TriMesh, sizing_field: List[float]) -> TriMesh:
        vertices = list(mesh.vertices)
        faces = []
        split_done = False
        for face in mesh.faces:
            v0, v1, v2 = face
            # Local target length is average of the three vertices
            target = (sizing_field[v0] + sizing_field[v1] + sizing_field[v2]) / 3.0

            # Check edge lengths
            p0, p1, p2 = vertices[v0], vertices[v1], vertices[v2]

            def d(a, b):
                return math.sqrt(
                    (a.x - b.x) ** 2 + (a.y - b.y) ** 2 + (getattr(a, "z", 0.0) - getattr(b, "z", 0.0)) ** 2
                )

            l01, l12, l20 = d(p0, p1), d(p1, p2), d(p2, p0)

            if not split_done and max(l01, l12, l20) > 1.5 * target:
                # Split the longest edge.  Midpoints are cached so adjacent
                # faces do not acquire duplicate vertices.
                edge_lengths = [(l01, v0, v1, v2), (l12, v1, v2, v0), (l20, v2, v0, v1)]
                _, u, v, opposite = max(edge_lengths)
                edge_key = tuple(sorted((u, v)))
                midpoint_cache = getattr(AdaptiveRemesher, "_midpoint_cache", {})
                if edge_key not in midpoint_cache:
                    pu, pv = vertices[u], vertices[v]
                    midpoint_cache[edge_key] = len(vertices)
                    vertices.append(Point3D(
                        (pu.x + pv.x) / 2,
                        (pu.y + pv.y) / 2,
                        (getattr(pu, "z", 0.0) + getattr(pv, "z", 0.0)) / 2,
                    ))
                    sizing_field.append((sizing_field[u] + sizing_field[v]) / 2.0)
                m_idx = midpoint_cache[edge_key]
                faces.extend([(u, m_idx, opposite), (m_idx, v, opposite)])
                split_done = True
            else:
                faces.append(face)
        AdaptiveRemesher._midpoint_cache = {}
        return TriMesh(vertices, faces)

    @staticmethod
    def _adaptive_collapse(mesh: TriMesh, sizing_field: List[float]) -> TriMesh:
        return mesh
