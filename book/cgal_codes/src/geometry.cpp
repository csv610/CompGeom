#include <compgeom/geometry.h>

#include <CGAL/Delaunay_triangulation_2.h>
#include <CGAL/Delaunay_triangulation_3.h>
#include <CGAL/Exact_predicates_inexact_constructions_kernel.h>
#include <CGAL/Object.h>
#include <CGAL/Surface_mesh.h>
#include <CGAL/convex_hull_2.h>
#include <CGAL/convex_hull_3.h>

#include <iterator>

namespace compgeom {
using K = CGAL::Exact_predicates_inexact_constructions_kernel;

static std::vector<K::Point_2> points2(const std::vector<Point2D>& points) {
  std::vector<K::Point_2> result;
  for (const auto& point : points) result.emplace_back(point.x, point.y);
  return result;
}
static std::vector<K::Point_3> points3(const std::vector<Point3D>& points) {
  std::vector<K::Point_3> result;
  for (const auto& point : points) result.emplace_back(point.x, point.y, point.z);
  return result;
}

class ConvexHull2D::Impl { public: std::vector<K::Point_2> points; };
ConvexHull2D::ConvexHull2D(std::vector<Point2D> p) : impl_(std::make_unique<Impl>()) { impl_->points = points2(p); }
ConvexHull2D::~ConvexHull2D() = default;
ConvexHull2D::ConvexHull2D(ConvexHull2D&&) noexcept = default;
ConvexHull2D& ConvexHull2D::operator=(ConvexHull2D&&) noexcept = default;
std::vector<Point2D> ConvexHull2D::compute() const {
  std::vector<K::Point_2> hull; CGAL::convex_hull_2(impl_->points.begin(), impl_->points.end(), std::back_inserter(hull));
  std::vector<Point2D> result; for (const auto& p : hull) result.push_back({p.x(), p.y()}); return result;
}

class ConvexHull3D::Impl { public: std::vector<K::Point_3> points; };
ConvexHull3D::ConvexHull3D(std::vector<Point3D> p) : impl_(std::make_unique<Impl>()) { impl_->points = points3(p); }
ConvexHull3D::~ConvexHull3D() = default;
ConvexHull3D::ConvexHull3D(ConvexHull3D&&) noexcept = default;
ConvexHull3D& ConvexHull3D::operator=(ConvexHull3D&&) noexcept = default;
Hull3DResult ConvexHull3D::compute() const {
  CGAL::Surface_mesh<K::Point_3> hull; CGAL::convex_hull_3(impl_->points.begin(), impl_->points.end(), hull);
  return {num_vertices(hull), num_faces(hull)};
}

class Delaunay2D::Impl { public: CGAL::Delaunay_triangulation_2<K> triangulation; };
Delaunay2D::Delaunay2D(std::vector<Point2D> p) : impl_(std::make_unique<Impl>()) { auto v = points2(p); impl_->triangulation.insert(v.begin(), v.end()); }
Delaunay2D::~Delaunay2D() = default;
Delaunay2D::Delaunay2D(Delaunay2D&&) noexcept = default;
Delaunay2D& Delaunay2D::operator=(Delaunay2D&&) noexcept = default;
Delaunay2DResult Delaunay2D::compute() const { return {impl_->triangulation.number_of_vertices(), impl_->triangulation.number_of_faces(), impl_->triangulation.is_valid(true)}; }

class Delaunay3D::Impl { public: CGAL::Delaunay_triangulation_3<K> triangulation; };
Delaunay3D::Delaunay3D(std::vector<Point3D> p) : impl_(std::make_unique<Impl>()) { auto v = points3(p); impl_->triangulation.insert(v.begin(), v.end()); }
Delaunay3D::~Delaunay3D() = default;
Delaunay3D::Delaunay3D(Delaunay3D&&) noexcept = default;
Delaunay3D& Delaunay3D::operator=(Delaunay3D&&) noexcept = default;
Delaunay3DResult Delaunay3D::compute() const { return {impl_->triangulation.number_of_vertices(), impl_->triangulation.number_of_finite_cells(), impl_->triangulation.is_valid(true)}; }

class Voronoi2D::Impl { public: std::vector<K::Point_2> points; };
Voronoi2D::Voronoi2D(std::vector<Point2D> p) : impl_(std::make_unique<Impl>()) { impl_->points = points2(p); }
Voronoi2D::~Voronoi2D() = default;
Voronoi2D::Voronoi2D(Voronoi2D&&) noexcept = default;
Voronoi2D& Voronoi2D::operator=(Voronoi2D&&) noexcept = default;
VoronoiResult Voronoi2D::compute() const { CGAL::Delaunay_triangulation_2<K> t; t.insert(impl_->points.begin(), impl_->points.end()); VoronoiResult r; for (auto e=t.finite_edges_begin();e!=t.finite_edges_end();++e){++r.finite_primal_features; CGAL::Object o=t.dual(*e); if(CGAL::object_cast<K::Segment_2>(&o))++r.segments; else if(CGAL::object_cast<K::Ray_2>(&o))++r.rays; else if(CGAL::object_cast<K::Line_2>(&o))++r.lines;} return r; }

class Voronoi3D::Impl { public: std::vector<K::Point_3> points; };
Voronoi3D::Voronoi3D(std::vector<Point3D> p) : impl_(std::make_unique<Impl>()) { impl_->points = points3(p); }
Voronoi3D::~Voronoi3D() = default;
Voronoi3D::Voronoi3D(Voronoi3D&&) noexcept = default;
Voronoi3D& Voronoi3D::operator=(Voronoi3D&&) noexcept = default;
VoronoiResult Voronoi3D::compute() const { CGAL::Delaunay_triangulation_3<K> t; t.insert(impl_->points.begin(), impl_->points.end()); VoronoiResult r; for (auto f=t.finite_facets_begin();f!=t.finite_facets_end();++f){++r.finite_primal_features; CGAL::Object o=t.dual(*f); if(CGAL::object_cast<K::Segment_3>(&o))++r.segments; else if(CGAL::object_cast<K::Ray_3>(&o))++r.rays; else if(CGAL::object_cast<K::Line_3>(&o))++r.lines;} return r; }
}
