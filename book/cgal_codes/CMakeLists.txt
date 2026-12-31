cmake_minimum_required(VERSION 3.20)
project(compgeom_cgal_examples LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

find_package(CGAL CONFIG REQUIRED)

include(GNUInstallDirs)
include(CMakePackageConfigHelpers)
include(FetchContent)

FetchContent_Declare(argparse
  GIT_REPOSITORY https://github.com/p-ranav/argparse.git
  GIT_TAG v3.2
  GIT_SHALLOW TRUE)
FetchContent_MakeAvailable(argparse)

add_library(compgeom_cgal STATIC src/polygon_decomposition.cpp src/geometry.cpp)
target_include_directories(compgeom_cgal PUBLIC
  $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
  $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}>
  $<INSTALL_INTERFACE:${CMAKE_INSTALL_INCLUDEDIR}>)
target_link_libraries(compgeom_cgal PUBLIC CGAL::CGAL)
target_compile_features(compgeom_cgal PUBLIC cxx_std_17)

function(add_cgal_target target source)
  add_executable(${target} ${source})
  target_link_libraries(${target} PRIVATE compgeom_cgal argparse)
  target_compile_features(${target} PRIVATE cxx_std_17)
endfunction()

add_cgal_target(convex_hull apps/convex_hull.cpp)
add_cgal_target(delaunay_mesher apps/delaunay_mesher.cpp)
add_cgal_target(voronoi apps/voronoi.cpp)
add_cgal_target(constrained_delaunay_mesh apps/constrained_delaunay_mesh.cpp)
add_cgal_target(constrained_voronoi apps/constrained_voronoi.cpp)
add_cgal_target(polygon_decomposition apps/polygon_decomposition_main.cpp)

add_cgal_target(arrangement_point_location examples/arrangement_point_location.cpp)
add_cgal_target(delaunay_triangulation examples/delaunay_triangulation.cpp)
add_cgal_target(polygon_boolean examples/polygon_boolean.cpp)
add_cgal_target(segment_intersection examples/segment_intersection.cpp)

add_cgal_target(verify_convex_hull tests/verify_convex_hull.cpp)
add_cgal_target(verify_voronoi tests/verify_voronoi.cpp)
add_cgal_target(verify_delaunay tests/verify_delaunay.cpp)

add_cgal_target(benchmark_convex_hull benchmarks/benchmark_convex_hull.cpp)
add_cgal_target(benchmark_delaunay_mesh benchmarks/benchmark_delaunay_mesh.cpp)
add_cgal_target(benchmark_voronoi benchmarks/benchmark_voronoi.cpp)

add_cgal_target(generate_points tools/generate_points.cpp)

install(DIRECTORY include/ DESTINATION ${CMAKE_INSTALL_INCLUDEDIR})
install(TARGETS compgeom_cgal EXPORT compgeom_cgalTargets
  ARCHIVE DESTINATION ${CMAKE_INSTALL_LIBDIR})
install(EXPORT compgeom_cgalTargets
  FILE compgeom_cgalTargets.cmake
  NAMESPACE compgeom::
  DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/compgeom_cgal)
configure_package_config_file(
  cmake/compgeom_cgalConfig.cmake.in
  ${CMAKE_CURRENT_BINARY_DIR}/compgeom_cgalConfig.cmake
  INSTALL_DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/compgeom_cgal)
install(FILES ${CMAKE_CURRENT_BINARY_DIR}/compgeom_cgalConfig.cmake
  DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/compgeom_cgal)
