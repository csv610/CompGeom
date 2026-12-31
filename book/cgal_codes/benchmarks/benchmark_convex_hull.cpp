#include <argparse/argparse.hpp>
#include <CGAL/Exact_predicates_inexact_constructions_kernel.h>
#include <CGAL/Surface_mesh.h>
#include <CGAL/convex_hull_2.h>
#include <CGAL/convex_hull_3.h>

#include <chrono>
#include <cstdint>
#include <iomanip>
#include <iostream>
#include <random>
#include <string>
#include <vector>

using Kernel = CGAL::Exact_predicates_inexact_constructions_kernel;
using Clock = std::chrono::steady_clock;

static void benchmark_2d(std::uint64_t seed) {
  std::mt19937_64 generator(seed);
  std::uniform_real_distribution<double> coordinate(0.0, 1.0);
  std::cout << "dimension,points,hull_vertices,seconds\n";
  for (const std::size_t count : {10ULL, 100ULL, 1000ULL, 10000ULL, 100000ULL, 1000000ULL}) {
    std::vector<Kernel::Point_2> points;
    points.reserve(count);
    for (std::size_t i = 0; i < count; ++i)
      points.emplace_back(coordinate(generator), coordinate(generator));
    std::vector<Kernel::Point_2> hull;
    const auto start = Clock::now();
    CGAL::convex_hull_2(points.begin(), points.end(), std::back_inserter(hull));
    const double seconds = std::chrono::duration<double>(Clock::now() - start).count();
    std::cout << "2," << count << ',' << hull.size() << ','
              << std::setprecision(10) << seconds << '\n';
  }
}

static void benchmark_3d(std::uint64_t seed) {
  std::mt19937_64 generator(seed);
  std::uniform_real_distribution<double> coordinate(0.0, 1.0);
  std::cout << "dimension,points,hull_vertices,hull_faces,seconds\n";
  for (const std::size_t count : {10ULL, 100ULL, 1000ULL, 10000ULL, 100000ULL, 1000000ULL}) {
    std::vector<Kernel::Point_3> points;
    points.reserve(count);
    for (std::size_t i = 0; i < count; ++i)
      points.emplace_back(coordinate(generator), coordinate(generator), coordinate(generator));
    CGAL::Surface_mesh<Kernel::Point_3> hull;
    const auto start = Clock::now();
    CGAL::convex_hull_3(points.begin(), points.end(), hull);
    const double seconds = std::chrono::duration<double>(Clock::now() - start).count();
    std::cout << "3," << count << ',' << num_vertices(hull) << ',' << num_faces(hull) << ','
              << std::setprecision(10) << seconds << '\n';
  }
}

int main(int argc, char** argv) {
  try {
    argparse::ArgumentParser program("benchmark_convex_hull");
    program.add_argument("-d", "--dimension").required().scan<'i', int>();
    program.add_argument("-s", "--seed").default_value(std::uint64_t{42}).scan<'u', std::uint64_t>();
    program.parse_args(argc, argv);
    const int requested_dimension = program.get<int>("--dimension");
    const auto random_seed = program.get<std::uint64_t>("--seed");
    if (requested_dimension != 2 && requested_dimension != 3)
      throw std::invalid_argument("dimension must be 2 or 3");
    if (requested_dimension == 2) benchmark_2d(random_seed);
    else benchmark_3d(random_seed);
  } catch (const std::exception& error) {
    std::cerr << "error: " << error.what() << '\n';
    return 1;
  }
}
