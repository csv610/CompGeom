#include <compgeom_cgal/io.h>

#include <argparse/argparse.hpp>
#include <compgeom_cgal/polygon_decomposition.h>
#include <CGAL/is_y_monotone_2.h>
#include <CGAL/partition_2.h>

#include <algorithm>
#include <iostream>

int main(int argc, char** argv) {
  try {
    argparse::ArgumentParser program("polygon_decomposition");
    program.add_argument("-i", "--input").required();
    program.parse_args(argc, argv);
    const auto points = compgeom::read_points_2d<compgeom::cgal::Polygon_point_2>(
        program.get<std::string>("--input"));
    compgeom::cgal::Polygon_2 polygon(points.begin(), points.end());
    const auto result = compgeom::cgal::decompose_polygon_2(polygon);
    const bool convex_valid = std::all_of(
        result.convex_pieces.begin(), result.convex_pieces.end(), [](const auto& piece) {
          return CGAL::is_convex_2(piece.vertices_begin(), piece.vertices_end());
        });
    const bool monotone_valid = std::all_of(
        result.y_monotone_pieces.begin(), result.y_monotone_pieces.end(), [](const auto& piece) {
          return CGAL::is_y_monotone_2(piece.vertices_begin(), piece.vertices_end());
        });
    std::cout << "input vertices: " << points.size()
              << "\nconvex pieces: " << result.convex_pieces.size()
              << "\nconvex partition valid: " << (convex_valid ? "true" : "false")
              << "\ny-monotone pieces: " << result.y_monotone_pieces.size()
              << "\ny-monotone partition valid: " << (monotone_valid ? "true" : "false")
              << "\ntriangles: " << result.triangles.size() << '\n';
  } catch (const std::exception& error) {
    std::cerr << "error: " << error.what() << '\n';
    return 1;
  }
}
