#pragma once

#include <CGAL/Exact_predicates_exact_constructions_kernel.h>
#include <CGAL/Polygon_2.h>

#include <array>
#include <list>
#include <vector>

namespace compgeom::cgal {

using Polygon_kernel = CGAL::Exact_predicates_exact_constructions_kernel;
using Polygon_point_2 = Polygon_kernel::Point_2;
using Polygon_2 = CGAL::Polygon_2<Polygon_kernel>;
using Polygon_piece_2 = CGAL::Polygon_2<Polygon_kernel, std::list<Polygon_point_2>>;
using Triangle_2 = std::array<Polygon_point_2, 3>;

struct Polygon_decomposition_2 {
  std::list<Polygon_piece_2> convex_pieces;
  std::list<Polygon_piece_2> y_monotone_pieces;
  std::vector<Triangle_2> triangles;
};

Polygon_decomposition_2 decompose_polygon_2(const Polygon_2& polygon);

} // namespace compgeom::cgal
