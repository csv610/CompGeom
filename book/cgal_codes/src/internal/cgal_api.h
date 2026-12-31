#pragma once

#include <CGAL/Constrained_Delaunay_triangulation_2.h>
#include <CGAL/Delaunay_mesh_face_base_2.h>
#include <CGAL/Delaunay_mesh_vertex_base_2.h>
#include <CGAL/Delaunay_triangulation_2.h>
#include <CGAL/Delaunay_triangulation_3.h>
#include <CGAL/Exact_predicates_inexact_constructions_kernel.h>
#include <CGAL/Surface_mesh.h>
#include <CGAL/Triangulation_data_structure_2.h>
#include <CGAL/convex_hull_2.h>
#include <CGAL/convex_hull_3.h>

#include <cstddef>
#include <iterator>
#include <vector>

namespace compgeom::cgal {

using Kernel = CGAL::Exact_predicates_inexact_constructions_kernel;
using Point_2 = Kernel::Point_2;
using Point_3 = Kernel::Point_3;
using Segment_2 = Kernel::Segment_2;
using Segment_3 = Kernel::Segment_3;
using Delaunay_2 = CGAL::Delaunay_triangulation_2<Kernel>;
using Delaunay_3 = CGAL::Delaunay_triangulation_3<Kernel>;
using Mesh_vertex_base_2 = CGAL::Delaunay_mesh_vertex_base_2<Kernel>;
using Mesh_face_base_2 = CGAL::Delaunay_mesh_face_base_2<Kernel>;
using Mesh_tds_2 = CGAL::Triangulation_data_structure_2<Mesh_vertex_base_2, Mesh_face_base_2>;
using Constrained_delaunay_2 = CGAL::Constrained_Delaunay_triangulation_2<Kernel, Mesh_tds_2>;

inline std::vector<Point_2> convex_hull_2(const std::vector<Point_2>& points) {
  std::vector<Point_2> hull;
  CGAL::convex_hull_2(points.begin(), points.end(), std::back_inserter(hull));
  return hull;
}

inline CGAL::Surface_mesh<Point_3> convex_hull_3(const std::vector<Point_3>& points) {
  CGAL::Surface_mesh<Point_3> hull;
  CGAL::convex_hull_3(points.begin(), points.end(), hull);
  return hull;
}

inline Delaunay_2 delaunay_2(const std::vector<Point_2>& points) {
  Delaunay_2 triangulation;
  triangulation.insert(points.begin(), points.end());
  return triangulation;
}

inline Delaunay_3 delaunay_3(const std::vector<Point_3>& points) {
  Delaunay_3 triangulation;
  triangulation.insert(points.begin(), points.end());
  return triangulation;
}

inline Constrained_delaunay_2 constrained_delaunay_2(
    const std::vector<Segment_2>& constraints) {
  Constrained_delaunay_2 triangulation;
  for (const Segment_2& constraint : constraints)
    triangulation.insert_constraint(constraint.source(), constraint.target());
  return triangulation;
}

struct Voronoi_statistics {
  std::size_t finite_primal_features = 0;
  std::size_t segments = 0;
  std::size_t rays = 0;
  std::size_t lines = 0;
};

inline Voronoi_statistics voronoi_2_statistics(const Delaunay_2& triangulation) {
  Voronoi_statistics result;
  for (auto edge = triangulation.finite_edges_begin();
       edge != triangulation.finite_edges_end(); ++edge) {
    ++result.finite_primal_features;
    const CGAL::Object dual = triangulation.dual(*edge);
    if (CGAL::object_cast<Segment_2>(&dual)) ++result.segments;
    else if (CGAL::object_cast<Kernel::Ray_2>(&dual)) ++result.rays;
    else if (CGAL::object_cast<Kernel::Line_2>(&dual)) ++result.lines;
  }
  return result;
}

inline Voronoi_statistics voronoi_3_statistics(const Delaunay_3& triangulation) {
  Voronoi_statistics result;
  for (auto facet = triangulation.finite_facets_begin();
       facet != triangulation.finite_facets_end(); ++facet) {
    ++result.finite_primal_features;
    const CGAL::Object dual = triangulation.dual(*facet);
    if (CGAL::object_cast<Segment_3>(&dual)) ++result.segments;
    else if (CGAL::object_cast<Kernel::Ray_3>(&dual)) ++result.rays;
    else if (CGAL::object_cast<Kernel::Line_3>(&dual)) ++result.lines;
  }
  return result;
}

} // namespace compgeom::cgal
