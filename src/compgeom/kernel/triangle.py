from __future__ import annotations
import math
from dataclasses import dataclass
from typing import Optional, TYPE_CHECKING, Tuple, List, Any
from decimal import Decimal

from compgeom.kernel.point import Point2D, Point3D
from compgeom.kernel.math_utils import EPSILON, cross_product, distance
from compgeom.intersect import ray_triangle_intersect

if TYPE_CHECKING:
    from compgeom.kernel.ray import Ray

@dataclass(frozen=True, slots=True)
class Triangle2D:
    v1: Point2D; v2: Point2D; v3: Point2D
    @property
    def vertices(self) -> Tuple[Point2D, Point2D, Point2D]: return (self.v1, self.v2, self.v3)
    def area(self) -> float: return area(self.v1, self.v2, self.v3)
    def contains_point(self, p: Point2D) -> bool: return contains_point(self.v1, self.v2, self.v3, p)
    def __repr__(self) -> str: return f"Triangle2D({self.v1}, {self.v2}, {self.v3})"

@dataclass(frozen=True, slots=True)
class Triangle3D:
    v1: Point3D; v2: Point3D; v3: Point3D
    @property
    def vertices(self) -> Tuple[Point3D, Point3D, Point3D]: return (self.v1, self.v2, self.v3)
    def area(self) -> float:
        e1, e2 = self.v2 - self.v1, self.v3 - self.v1
        return 0.5 * e1.cross(e2).length()
    def intersect_ray(self, ray: Ray[Point3D]) -> Optional[float]:
        res = ray_triangle_intersect((ray.origin.x, ray.origin.y, ray.origin.z), 
                                   (ray.direction.x, ray.direction.y, ray.direction.z),
                                   (self.v1.x, self.v1.y, self.v1.z),
                                   (self.v2.x, self.v2.y, self.v2.z),
                                   (self.v3.x, self.v3.y, self.v3.z))
        return res[0] if res else None
    def __repr__(self) -> str: return f"Triangle3D({self.v1}, {self.v2}, {self.v3})"

def orientation_sign(a, b, c):
    from compgeom.kernel.predicates import orient2d
    return orient2d(a, b, c)

def orientation(a: Point2D, b: Point2D, c: Point2D) -> float:
    return 0.5 * cross_product(a, b, c)

def circumcenter(p1: Point2D, p2: Point2D, p3: Point2D) -> Optional[Point2D]:
    x1, y1 = p1.x, p1.y
    x2, y2 = p2.x, p2.y
    x3, y3 = p3.x, p3.y
    d = 2 * (x1 * (y2 - y3) + x2 * (y3 - y1) + x3 * (y1 - y2))
    if abs(d) < 1e-12: return None
    ux = ((x1**2 + y1**2) * (y2 - y3) + (x2**2 + y2**2) * (y3 - y1) + (x3**2 + y3**2) * (y1 - y2)) / d
    uy = ((x1**2 + y1**2) * (x3 - x2) + (x2**2 + y2**2) * (x1 - x3) + (x3**2 + y3**2) * (x2 - x1)) / d
    return Point2D(ux, uy)

triangle_circumcenter = circumcenter

def area(a: Point2D, b: Point2D, c: Point2D) -> float:
    return abs(orientation(a, b, c))


def triangle_incenter(a: Point2D, b: Point2D, c: Point2D) -> Optional[Point2D]:
    ab, bc, ca = distance(a, b), distance(b, c), distance(c, a)
    perimeter = ab + bc + ca
    if perimeter <= EPSILON:
        return None
    return Point2D(
        (bc * a.x + ca * b.x + ab * c.x) / perimeter,
        (bc * a.y + ca * b.y + ab * c.y) / perimeter,
    )


def triangle_inradius(a: Point2D, b: Point2D, c: Point2D) -> float:
    perimeter = distance(a, b) + distance(b, c) + distance(c, a)
    return 2.0 * area(a, b, c) / perimeter if perimeter > EPSILON else 0.0

def contains_point(v1, v2, v3=None, p=None) -> bool:
    if p is None:
        p = v2
        v1, v2, v3 = v1.vertices
    def sign(p1, p2, p3): return (p1.x - p3.x) * (p2.y - p3.y) - (p2.x - p3.x) * (p1.y - p3.y)
    d1 = sign(p, v1, v2); d2 = sign(p, v2, v3); d3 = sign(p, v3, v1)
    has_neg = (d1 < 0) or (d2 < 0) or (d3 < 0)
    has_pos = (d1 > 0) or (d2 > 0) or (d3 > 0)
    return not (has_neg and has_pos)

__all__ = ["orientation_sign", "circumcenter", "triangle_circumcenter", "triangle_incenter", "triangle_inradius", "Triangle2D", "Triangle3D", "area", "contains_point"]
