#include <compgeom_cgal/polygon_decomposition.h>

#include <CGAL/Constrained_Delaunay_triangulation_2.h>
#include <CGAL/Triangulation_data_structure_2.h>
#include <CGAL/partition_2.h>

#include <stdexcept>

namespace compgeom::cgal {

Polygon_decomposition_2 decompose_polygon_2(const Polygon_2& polygon) {
  if (polygon.size() < 3 || !polygon.is_simple())
    throw std::invalid_argument("polygon must be simple and contain at least 3 vertices");
  Polygon_2 normalized = polygon;
  if (normalized.is_clockwise_oriented()) normalized.reverse_orientation();

  Polygon_decomposition_2 result;
  CGAL::approx_convex_partition_2(normalized.vertices_begin(), normalized.vertices_end(),
                                  std::back_inserter(result.convex_pieces));
  CGAL::y_monotone_partition_2(normalized.vertices_begin(), normalized.vertices_end(),
                               std::back_inserter(result.y_monotone_pieces));

  using CDT = CGAL::Constrained_Delaunay_triangulation_2<Polygon_kernel>;
  CDT triangulation;
  for (auto vertex = normalized.vertices_begin(); vertex != normalized.vertices_end(); ++vertex)
    triangulation.insert(*vertex);
  for (std::size_t i = 0; i < normalized.size(); ++i)
    triangulation.insert_constraint(normalized[i], normalized[(i + 1) % normalized.size()]);
  for (auto face = triangulation.finite_faces_begin();
       face != triangulation.finite_faces_end(); ++face) {
    const Polygon_point_2 center = CGAL::centroid(face->vertex(0)->point(),
                                                  face->vertex(1)->point(),
                                                  face->vertex(2)->point());
    if (normalized.bounded_side(center) != CGAL::ON_UNBOUNDED_SIDE)
      result.triangles.push_back({face->vertex(0)->point(), face->vertex(1)->point(),
                                  face->vertex(2)->point()});
  }
  return result;
}

} // namespace compgeom::cgal
