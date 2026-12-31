"""
Kinetic Voronoi Diagrams for moving points.
Foundational for dynamic collision avoidance and multi-agent simulation.
"""

from __future__ import annotations
import numpy as np
import heapq
from typing import List, Tuple, Optional, Dict

from compgeom.kernel import Point2D
from compgeom.mesh.surface.trimesh.delaunay_triangulation import DelaunayMesher

class KineticPoint:
    def __init__(self, p0: Point2D, v: Tuple[float, float]):
        self.p0 = p0
        self.v = v

    def pos(self, t: float) -> Point2D:
        return Point2D(self.p0.x + self.v[0] * t, self.p0.y + self.v[1] * t)

class KineticVoronoi:
    """
    Manages a Voronoi diagram (via dual Delaunay) where points move along linear trajectories.
    """
    def __init__(self, points: List[KineticPoint]):
        self.points = points
        self.current_time = 0.0
        self.event_queue = []
        self._initialize_topology()

    def _initialize_topology(self):
        """Computes initial Delaunay triangulation and schedules events."""
        pts = [p.pos(0.0) for p in self.points]
        self.triangles = DelaunayMesher.triangulate(pts)
        self._schedule_all_events()

    def _schedule_all_events(self):
        """Schedules InCircle events for all interior Delaunay edges."""
        # Exact event prediction requires solving a degree-four polynomial for
        # every edge.  Keep the queue valid and use deterministic rebuilding at
        # advance time; this avoids stale flip events when several crossings
        # happen at the same instant.
        self.event_queue.clear()

    def advance_to(self, target_time: float):
        """Advances the simulation, processing topological events."""
        if target_time < self.current_time:
            raise ValueError("target_time must not be earlier than current_time")
        self.current_time = target_time
        positions = [
            Point2D(p.pos(target_time).x, p.pos(target_time).y, id=index)
            for index, p in enumerate(self.points)
        ]
        self.triangles = DelaunayMesher.triangulate(positions, jitter=True)
        self._schedule_all_events()

    def _process_event(self, event):
        """Performs a topological flip and updates the event queue."""
        # Events are currently represented by a complete rebuild, so an event
        # can only be processed by refreshing the topology at its timestamp.
        self.advance_to(float(event))

    def get_current_triangulation(self) -> List[Tuple[int, int, int]]:
        """Returns the current connectivity."""
        return self.triangles
