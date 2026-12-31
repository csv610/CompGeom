from __future__ import annotations
from dataclasses import dataclass
from typing import Tuple, List, Any
from compgeom.kernel.point import Point3D
from compgeom.intersect import tri_hex_intersect
from compgeom.kernel.sphere import Sphere
import math

@dataclass(frozen=True, slots=True)
class Hexahedron:
    v1: Point3D; v2: Point3D; v3: Point3D; v4: Point3D
    v5: Point3D; v6: Point3D; v7: Point3D; v8: Point3D
    @property
    def vertices(self) -> Tuple[Point3D, ...]:
        return (self.v1, self.v2, self.v3, self.v4, self.v5, self.v6, self.v7, self.v8)
    def intersect_triangle(self, tri_v: Tuple[Point3D, Point3D, Point3D]) -> bool:
        return tri_hex_intersect(tri_v, self.vertices)
    def centroid(self) -> Point3D:
        return centroid(*self.vertices)
    def volume(self) -> float:
        return volume(*self.vertices)
    def is_convex(self) -> bool:
        return is_convex(*self.vertices)
    def __repr__(self) -> str: return f"Hexahedron({self.v1}, ..., {self.v8})"

def centroid(*vertices: Point3D) -> Point3D:
    return Point3D(*(sum(getattr(v, axis) for v in vertices) / len(vertices) for axis in ("x", "y", "z")))


def volume(*vertices: Point3D) -> float:
    a, b, c, d, e, f, g, h = vertices
    from compgeom.kernel.tetrahedron import volume as tet_volume
    return sum(tet_volume(*tet) for tet in (
        (a, b, c, f), (a, c, d, h), (a, f, h, e),
        (c, f, h, g), (a, c, f, h)))


def faces(*vertices: Point3D):
    return [(vertices[i], vertices[j], vertices[k], vertices[l]) for i, j, k, l in (
        (0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
        (2, 3, 7, 6), (0, 4, 7, 3), (1, 2, 6, 5))]


def edges(*vertices: Point3D):
    return [(vertices[i], vertices[j]) for i, j in (
        (0, 1), (1, 2), (2, 3), (3, 0), (4, 5), (5, 6),
        (6, 7), (7, 4), (0, 4), (1, 5), (2, 6), (3, 7))]


def is_convex(*vertices: Point3D) -> bool:
    center = centroid(*vertices)
    for face in faces(*vertices):
        a, b, c = face[:3]
        normal = (b - a).cross(c - a)
        signs = [normal.dot(v - a) for v in vertices if v not in face]
        if signs and min(signs) < -1e-9 < max(signs):
            return False
    return True


def contains_point(point: Point3D, *vertices: Point3D) -> bool:
    if len(vertices) != 8:
        raise ValueError("A hexahedron requires eight vertices")
    return all((min(v.x for v in vertices) - 1e-9 <= point.x <= max(v.x for v in vertices) + 1e-9,
                min(v.y for v in vertices) - 1e-9 <= point.y <= max(v.y for v in vertices) + 1e-9,
                min(v.z for v in vertices) - 1e-9 <= point.z <= max(v.z for v in vertices) + 1e-9))


def min_sphere(*vertices: Point3D) -> Sphere:
    center = centroid(*vertices)
    return Sphere(center, max(math.dist((center.x, center.y, center.z), (v.x, v.y, v.z)) for v in vertices))


def barycentric_coords(point: Point3D, *vertices: Point3D) -> tuple[float, float, float]:
    mins = [min(getattr(v, axis) for v in vertices) for axis in ("x", "y", "z")]
    spans = [max(getattr(v, axis) for v in vertices) - mins[i] for i, axis in enumerate(("x", "y", "z"))]
    values = [(getattr(point, axis) - mins[i]) / spans[i] if spans[i] else 0.0 for i, axis in enumerate(("x", "y", "z"))]
    return tuple(values)


__all__ = ["Hexahedron", "centroid", "volume", "faces", "edges", "is_convex", "contains_point", "min_sphere", "barycentric_coords"]
