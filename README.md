# CompGeom: Computational Geometry Library

A Python library and command-line suite for geometric modeling, mesh processing, and spatial analysis.

## Table of Contents

### Part I: Foundations & Core Geometry
1. **Introduction**
   - Overview
   - Installation
2. **Geometric Primitives**
   - Point and Point3D
   - Geometric Predicates (Orientation, Incircle)
   - Fundamental Calculations (Cross Product, Dot Product, Distances)
3. **High-Level Shape Objects**
   - 2D Shapes (Triangle, Square, Rectangle, Circle)
   - 3D Shapes (Sphere, Cube, Cuboid, Tetrahedron, Hexahedron)
   - Linear Objects (LineSegment, Ray, Plane)

### Part II: Polygon Processing
4. **Basic Polygon Algorithms**
   - Orientation & Properties (Area, Centroid, Diameter)
   - Containment, Visibility & Kernel
   - Convex Hull (Graham Scan, Monotone Chain)
5. **Advanced Polygon Transformations**
   - Polygon Smoothing (Mean Curvature Flow)
   - Polygon Decomposition (Triangulation, Convex, Monotone, Trapezoidal, Visibility)
   - Concave Part Identification (Reflex Vertices)
   - Random Polygon Generation (PolygonGenerator)
6. **Spatial Polygon Operations**
   - Circle Packing (Hexagonal Grid)
   - Distance Maps (Eikonal Equation / Fast Sweeping Method)
   - Medial Axis & Skeletal Structures
   - Planar Subdivisions (DCEL)
   - Polygon Boolean Operations (Union)

### Part III: Mesh Processing & Modeling
7. **Mesh Architecture**
   - Mesh Types (Triangle, Quad, Tet, Hex)
   - Mesh Topology & Adjacency Queries (`MeshTopology`)
   - Mesh Queries (`num_nodes`, `num_edges`, `num_faces`, `num_cells`)
   - **`MeshInformation`**: High-level, parallelized mesh analysis (Topology, Geometry, Manifoldness)
   - Topology Extraction (`extract_edges`, `extract_faces`)
   - Mesh Loading (STL, OFF, OBJ Support via `MeshImporter`)
8. **Mesh Refinement & Reordering**
   - Triangle Mesh Refinement (Linear & Uniform)
   - Non-Obtuse Triangulation (Steiner Point Insertion)
   - Angle-Bounded Remeshing (Edge Flip/Split/Collapse)
   - Bandwidth Reduction (Reverse Cuthill-McKee)
   - Nodal Renumbering (`reorder_nodes`)
9. **Mesh Optimization & Analysis**
   - Parallelized Mesh Analysis (Topology, Geometry, Manifoldness)
   - Mesh Smoothing (Laplacian, Taubin)
   - Mesh Coloring (Vertex & Element)
   - Triangle-to-Quad Conversion
   - Mesh Topology Transfer (Harmonic Mapping)
   - Spectral Geometry (HKS, WKS, Diffusion Distance)
   - Stochastic PDE Solvers (Walk on Spheres/Stars)
   - Mesh Graph Construction (`build_vertex_vertex_graph`, `build_dual_graph`)
   - Spanning Trees & Graph Traversal (BFS, DFS)
10. **Volumetric Modeling**
    - Mesh Voxelization (Native & OpenVDB)
    - Filtered Tetrahedral Meshing (Generalized Winding Number)
    - Mesh I/O (STL, OFF, OBJ Support)

### Part IV: Spatial Algorithms & Visualization
11. **Combinatorial Sequences**
    - Davenport-Schinzel Sequences (Lower Envelopes)
12. **Point Cloud Operations**
     - Point Generation (Halton, Sobol, Hammersley, Latin Hypercube, Random, Poisson Disk)
     - Point Sampling (Circle, Rectangle, Triangle, Cube, Sphere)
     - Protected Point Simplification (Voxel Grid Decimation)
     - Closest/Farthest Pair Analysis
13. **Grid & Path Generation**
    - Space-Filling Curves (Hilbert, Peano, Morton, ZigZag, Sweep)
    - Random Walks (2D, 3D, Self-Avoiding)
14. **Visualization & Export**
    - SVG Generation
    - PNG Export (System Utility Support)
    - Mesh Adjacency Matrix Visualization
15. **Spatial Indexing**
    - R-tree Implementation

---

## Installation

Install the library in editable mode for development:

```bash
pip install -e .
```

---

## Detailed Examples & Explanations

Complete Python examples for the algorithms listed in this README are collected in [docs/algorithm_examples.md](docs/algorithm_examples.md).

### 1. Polygon Generation & Smoothing
**Objective:** Generate a random irregular polygon and transform it into a circle while preserving its perimeter.

```python
from compgeom.polygon import PolygonGenerator, PolygonalMeanCurvatureFlow

# 1. Generate a random concave polygon
polygon = PolygonGenerator.concave(n_points=20)

# 2. Resample to 100 uniform points
resampled = PolygonalMeanCurvatureFlow.resample_polygon(polygon, n_points=100)

# 3. Apply Mean Curvature Flow (MCF)
smoothed = PolygonalMeanCurvatureFlow.smooth(resampled, iterations=200)
```

### 2. Polygon Decomposition & Kernel
**Objective:** Decompose a polygon into useful substructures and compute its visibility kernel.

```python
from compgeom import Point2D, Polygon, PolygonDecomposer, polygon_kernel

polygon = [Point2D(0, 0), Point2D(4, 0), Point2D(4, 4), Point2D(2, 2), Point2D(0, 4)]

tri_mesh = PolygonDecomposer.triangulate(polygon)
convex_mesh = PolygonDecomposer.convex_decomposition(polygon)
monotone_mesh = PolygonDecomposer.monotone_decomposition(polygon)
trapezoid_mesh = PolygonDecomposer.trapezoidal_decomposition(polygon)
visibility_mesh = PolygonDecomposer.visibility_decomposition(polygon)

kernel = Polygon(polygon).kernel()
kernel2 = polygon_kernel(polygon)
```

### 3. High-Performance Point Cloud Simplification
**Objective:** Reduce a massive point set while protecting specific points from removal.

```python
from compgeom import PointSimplifier

# Protect critical boundary or landmark points
protected = {0, 10, 50}

# ratio=0.001 means grid size is 0.1% of bounding box diagonal
simplified = PointSimplifier.simplify(points, ratio=0.001, protected_ids=protected)
```

### 4. Mesh Topology Transfer
**Objective:** Map the triangulation from one polygonal boundary to a completely different boundary shape while minimizing geometric distortion using **Harmonic Mapping**.

```python
from compgeom.mesh import TriMesh, MeshTransfer

# 1. Load a source mesh (e.g., a high-quality grid in a square)
source = TriMesh.from_file("square_grid.obj")

# 2. Define a new target boundary (e.g., an L-shape)
target_poly = [Point2D(0,0), Point2D(2,0), Point2D(2,1), Point2D(1,1), Point2D(1,2), Point2D(0,2)]

# 3. Transfer the topology
# This solves the discrete Laplace equation for internal vertex positions
new_mesh = MeshTransfer.transfer(source, target_poly)
```

### 5. Mesh Renumbering & Bandwidth Reduction
**Objective:** Load a mesh and reorder its vertices to optimize matrix bandwidth.

```python
from compgeom.mesh import TriMesh, CuthillMcKee

# 1. Load directly from OBJ file
mesh = TriMesh.from_file("model.obj")

# 2. Compute Reverse Cuthill-McKee (RCM) permutation
new_indices = CuthillMcKee.reorder_vertices(mesh)

# 3. Apply renumbering (automatically updates all face connectivity)
mesh.reorder_nodes(new_indices)
```

### 6. Mesh Voxelization (Surface & Volume)
**Objective:** Convert a 3D triangular mesh into a solid voxel grid.

```python
from compgeom.mesh import TriMesh, MeshVoxelizer

mesh = TriMesh.from_file("model.obj")

# fill_interior=True uses a scanline algorithm to fill the volume
voxels = MeshVoxelizer.voxelize(mesh, voxel_size=0.01, fill_interior=True)
```


### 7. Delaunay Triangulation & Mesh Merging
**Objective:** Triangulate a point set using the optimized Edge Flip algorithm and merge it with another mesh.

```python
from compgeom.mesh.trimesh import DelaunayMesher, PlatonicSolid

# 1. Generate points and triangulate using Edge Flip
points = [Point2D(0,0), Point2D(1,0), Point2D(0,1), Point2D(1,1), Point2D(0.5, 0.5)]
mesh1 = DelaunayMesher.triangulate(points, algorithm="edge_flip")

# 2. Generate a Platonic Solid (e.g., Tetrahedron)
tetra = PlatonicSolid.tetrahedron(size=2.0)

# 3. Merge meshes (Optimized via Incremental Seeding)
# Note: Merge works best for TriMesh objects
merged = DelaunayMesher.merge(mesh1, tetra)
```

### 8. Multi-Format Mesh I/O
**Objective:** Import a mesh from OFF format and export it to STL.

```python
from compgeom.mesh.trimesh import MeshImporter, MeshExporter

# 1. Import
mesh = MeshImporter.import_mesh("model.off")

# 2. Export to various formats
MeshExporter.export_mesh(mesh, "model.obj")
MeshExporter.export_mesh(mesh, "model.stl")
```
---


### 9. Polygon Boolean Operations (Union)
**Objective:** Compute the union of two overlapping polygons.

```python
from compgeom.polygon.polygon_boolean import polygon_union
from compgeom import Point2D

poly_a = [Point2D(0,0), Point2D(2,0), Point2D(2,2), Point2D(0,2)]
poly_b = [Point2D(1,1), Point2D(3,1), Point2D(3,3), Point2D(1,3)]

# Compute the union
union_poly = polygon_union(poly_a, poly_b)
```

### 10. Spatial Indexing with R-tree
**Objective:** Efficiently query spatial objects using an R-tree.

```python
from compgeom.index.rtree import RTree, BoundingBox

tree = RTree[int](max_entries=16)
bbox = BoundingBox.from_point(10.0, 10.0, padding=2.0)

# Insert an item with its bounding box
tree.insert(bbox, item=42)

# Query intersecting bounding boxes
results = tree.query(BoundingBox.from_point(11.0, 11.0, padding=1.0))
```

### 11. Mesh Adjacency Matrix Visualization
**Objective:** Compute and visualize the spatial adjacency matrix of a mesh.

```python
from compgeom.graphics.mesh_adjacency_matrix import compute_adjacency_matrix
# Utilizing the R-tree to compute spatial adjacency
matrix = compute_adjacency_matrix(mesh)
```

### 12. Constrained Delaunay Triangulation (CDT)
**Objective:** Triangulate a domain with specific boundary edges and holes.

```python
from compgeom.mesh import constrained_delaunay_triangulation
from compgeom import Point2D

outer = [Point2D(0,0), Point2D(5,0), Point2D(5,5), Point2D(0,5)]
holes = [[Point2D(2,2), Point2D(3,2), Point2D(3,3), Point2D(2,3)]]

triangles, edges = constrained_delaunay_triangulation(outer, holes)
```

### 13. Diffusion Distance & Embedding
**Objective:** Compute intrinsic distances on a manifold using spectral analysis.

```python
from compgeom.mesh import TriMesh
from compgeom.mesh.volume.spectral_geometry import SpectralGeometry

mesh = TriMesh.from_file("manifold.obj")
# Compute diffusion distance between vertex 0 and 100 at time t=1.0
dist = SpectralGeometry.compute_diffusion_distance(mesh, 0, 100, t=1.0)

# Get 10-dimensional diffusion embedding
embedding = SpectralGeometry.compute_diffusion_embedding(mesh, t=1.0, k=10)
```

### 14. Mesh Graph & Spanning Trees
**Objective:** Construct a dual graph from a mesh and compute its BFS spanning tree.

```python
from compgeom.algo import build_dual_graph

# 1. Build the dual graph (face-face connectivity for surfaces)
# Returns a list of MeshGraph objects (one per connected component)
graphs = build_dual_graph(mesh)

if graphs:
    graph = graphs[0]
    # 2. Access graph properties
    nodes, edges = graph.nodes, graph.edges
    
    # 3. Compute a BFS spanning tree starting from node 0
    # Works on both vertex-vertex and dual (face/cell) graphs
    tree_edges = graph.bfs_tree(start_node=0)
```

---

## Command-Line Interface (CLI) Quick-Start

| Command | Description | Example |
| :--- | :--- | :--- |
| `mesh_transfer` | Map mesh to new boundary | `compgeom mesh_transfer --input sq.obj --output circle.obj` |
| `identify_concave_parts`| Find reflex vertices | `compgeom identify_concave_parts --poly 0 0 10 0 10 10 5 5 0 10` |
| `convex_decomposition` | Decompose a polygon and visualize the convex pieces | `compgeom convex_decomposition --poly ... --output pieces.png` |
| `simple_tri2quads` | Convert triangles to quads | `compgeom simple_tri2quads in.obj out.obj` |
| `point_simplification` | $O(N)$ point cloud decimation | `compgeom point_simplification --n 1000000 --ratio 0.005` |
| `mesh_refinement` | Increase mesh resolution | `compgeom mesh_refinement --input in.obj --max_area 0.01` |
| `mesh_voxelization` | Convert 3D mesh to voxels | `compgeom mesh_voxelization --input model.obj --fill` |

---

## Project Structure

- `src/compgeom/` - Core package:
    - `geo_math/`: geometric primitives and numeric helpers.
    - `polygon/`: polygon algorithms, kernel and visibility queries, decomposition helpers, smoothing, medial axis, and DCEL helpers.
    - `mesh/`: mesh data structures, topology, I/O, refinement, transfer, voxelization, and triangulation helpers.
    - `algo/`: higher-level algorithms such as `PointSimplifier`, `PointSampler`, `DavenportSchinzel`, `RectanglePacker`, and `SpaceFillingCurves`.
    - `graphics/`: SVG/PNG export utilities.
- `src/compgeom/cli/` - CLI script implementations.
- `tests/` - Unit and CLI regression tests for a subset of the library surface.

## Development & Testing

```bash
pytest tests
```
