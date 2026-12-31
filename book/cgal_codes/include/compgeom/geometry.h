#pragma once

#include <cstddef>
#include <memory>
#include <vector>

namespace compgeom {

struct Point2D { double x = 0.0; double y = 0.0; };
struct Point3D { double x = 0.0; double y = 0.0; double z = 0.0; };

class ConvexHull2D {
public:
  explicit ConvexHull2D(std::vector<Point2D> points);
  ~ConvexHull2D();
  ConvexHull2D(ConvexHull2D&&) noexcept;
  ConvexHull2D& operator=(ConvexHull2D&&) noexcept;
  ConvexHull2D(const ConvexHull2D&) = delete;
  ConvexHull2D& operator=(const ConvexHull2D&) = delete;
  std::vector<Point2D> compute() const;
private:
  class Impl;
  std::unique_ptr<Impl> impl_;
};

struct Hull3DResult {
  std::size_t vertices = 0;
  std::size_t faces = 0;
};

class ConvexHull3D {
public:
  explicit ConvexHull3D(std::vector<Point3D> points);
  ~ConvexHull3D();
  ConvexHull3D(ConvexHull3D&&) noexcept;
  ConvexHull3D& operator=(ConvexHull3D&&) noexcept;
  ConvexHull3D(const ConvexHull3D&) = delete;
  ConvexHull3D& operator=(const ConvexHull3D&) = delete;
  Hull3DResult compute() const;
private:
  class Impl;
  std::unique_ptr<Impl> impl_;
};

struct Delaunay2DResult {
  std::size_t vertices = 0;
  std::size_t finite_faces = 0;
  bool valid = false;
};

class Delaunay2D {
public:
  explicit Delaunay2D(std::vector<Point2D> points);
  ~Delaunay2D();
  Delaunay2D(Delaunay2D&&) noexcept;
  Delaunay2D& operator=(Delaunay2D&&) noexcept;
  Delaunay2D(const Delaunay2D&) = delete;
  Delaunay2D& operator=(const Delaunay2D&) = delete;
  Delaunay2DResult compute() const;
private:
  class Impl;
  std::unique_ptr<Impl> impl_;
};

struct Delaunay3DResult {
  std::size_t vertices = 0;
  std::size_t finite_cells = 0;
  bool valid = false;
};

class Delaunay3D {
public:
  explicit Delaunay3D(std::vector<Point3D> points);
  ~Delaunay3D();
  Delaunay3D(Delaunay3D&&) noexcept;
  Delaunay3D& operator=(Delaunay3D&&) noexcept;
  Delaunay3D(const Delaunay3D&) = delete;
  Delaunay3D& operator=(const Delaunay3D&) = delete;
  Delaunay3DResult compute() const;
private:
  class Impl;
  std::unique_ptr<Impl> impl_;
};

struct VoronoiResult {
  std::size_t finite_primal_features = 0;
  std::size_t segments = 0;
  std::size_t rays = 0;
  std::size_t lines = 0;
};

class Voronoi2D {
public:
  explicit Voronoi2D(std::vector<Point2D> points);
  ~Voronoi2D();
  Voronoi2D(Voronoi2D&&) noexcept;
  Voronoi2D& operator=(Voronoi2D&&) noexcept;
  Voronoi2D(const Voronoi2D&) = delete;
  Voronoi2D& operator=(const Voronoi2D&) = delete;
  VoronoiResult compute() const;
private:
  class Impl;
  std::unique_ptr<Impl> impl_;
};

class Voronoi3D {
public:
  explicit Voronoi3D(std::vector<Point3D> points);
  ~Voronoi3D();
  Voronoi3D(Voronoi3D&&) noexcept;
  Voronoi3D& operator=(Voronoi3D&&) noexcept;
  Voronoi3D(const Voronoi3D&) = delete;
  Voronoi3D& operator=(const Voronoi3D&) = delete;
  VoronoiResult compute() const;
private:
  class Impl;
  std::unique_ptr<Impl> impl_;
};

} // namespace compgeom
