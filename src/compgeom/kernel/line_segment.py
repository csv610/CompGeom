from __future__ import annotations
import math
from dataclasses import dataclass
from typing import Optional, Tuple, Generic, TypeVar
from compgeom.kernel.point import Point2D, Point3D
from compgeom.kernel.math_utils import EPSILON, distance, dist_point_to_segment
from compgeom.intersect import intersect_segments_2d, intersect_proper_2d, ray_segment_intersect_2d

PointType = TypeVar('PointType', 'Point2D', 'Point3D')

@dataclass(frozen=True, slots=True)
class LineSegment(Generic[PointType]):
    start: PointType; end: PointType
    def length(self) -> float: return self.start.distance_to(self.end)
    def midpoint(self) -> PointType: return (self.start + self.end) * 0.5
    def direction(self) -> PointType:
        delta = self.end - self.start
        length = delta.length()
        return delta / length if length > EPSILON else delta
    def distance_to_point(self, point: PointType) -> float:
        if isinstance(point, Point2D):
            return dist_point_to_segment(point, self.start, self.end)
        return point.distance_to(self.start) if self.length() <= EPSILON else min(
            point.distance_to(self.start), point.distance_to(self.end)
        )
    def __repr__(self) -> str: return f"LineSegment({self.start} -> {self.end})"

def intersect_lines(p1: Point2D, p2: Point2D, p3: Point2D, p4: Point2D) -> Optional[Point2D]:
    return intersect_segments_2d(p1, p2, p3, p4)

def intersect_proper(a: Point2D, b: Point2D, c: Point2D, d: Point2D) -> bool:
    return intersect_proper_2d(a, b, c, d)

def is_on_segment(p: Point2D, start: Point2D, end: Point2D) -> bool:
    return math.isclose(distance(start, p) + distance(p, end), distance(start, end), abs_tol=EPSILON)

def segment_angle(p1: Point2D, p2: Point2D) -> float:
    return math.atan2(p2.y - p1.y, p2.x - p1.x)


def segment_midpoint(start: Point2D, end: Point2D) -> Point2D:
    return Point2D((start.x + end.x) / 2.0, (start.y + end.y) / 2.0)


midpoint = segment_midpoint
angle = segment_angle
distance_to_point = dist_point_to_segment
contains_point = is_on_segment

def intersect_ray(origin: Point2D, angle: float, start: Point2D, end: Point2D) -> Tuple[float, Point2D] | None:
    dir = Point2D(math.cos(angle), math.sin(angle))
    t = ray_segment_intersect_2d(origin, dir, start, end)
    return (t, origin + dir * t) if t is not None else None

__all__ = ["segment_angle", "angle", "segment_midpoint", "midpoint", "is_on_segment", "contains_point", "distance_to_point", "LineSegment", "intersect_lines", "intersect_proper", "intersect_ray"]
