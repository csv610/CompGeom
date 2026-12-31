
import unittest
import numpy as np
from compgeom.algo.mesh_graph import build_vertex_vertex_graph, build_dual_graph, MeshGraph

class MockMesh:
    def __init__(self, vertices=None, faces=None, cells=None):
        self.vertices = vertices if vertices is not None else []
        self.faces = faces if faces is not None else []
        self.cells = cells if cells is not None else []

class TestMeshGraphComponents(unittest.TestCase):
    def test_single_component_vv(self):
        # Single triangle
        mesh = MockMesh(vertices=[[0,0,0], [1,0,0], [0,1,0]], faces=[[0, 1, 2]])
        graphs = build_vertex_vertex_graph(mesh)
        self.assertIsInstance(graphs, list)
        self.assertEqual(len(graphs), 1)
        self.assertEqual(graphs[0].num_nodes(), 3)

    def test_multi_component_vv(self):
        # Two separate triangles
        mesh = MockMesh(
            vertices=np.zeros((6, 3)), 
            faces=[[0, 1, 2], [3, 4, 5]]
        )
        graphs = build_vertex_vertex_graph(mesh)
        self.assertEqual(len(graphs), 2)
        # Components are sorted by starting node index
        self.assertEqual(set(graphs[0].nodes), {0, 1, 2})
        self.assertEqual(set(graphs[1].nodes), {3, 4, 5})

    def test_isolated_vertices(self):
        # 1 triangle and 2 isolated nodes
        mesh = MockMesh(vertices=np.zeros((5, 3)), faces=[[0, 1, 2]])
        graphs = build_vertex_vertex_graph(mesh)
        self.assertEqual(len(graphs), 3) # 1 triangle component + 2 isolated nodes
        
        comp_sizes = sorted([g.num_nodes() for g in graphs])
        self.assertEqual(comp_sizes, [1, 1, 3])

    def test_dual_graph_components(self):
        # Two pairs of sharing triangles
        # Pair 1: (0,1,2)-(1,2,3), Pair 2: (4,5,6)-(5,6,7)
        mesh = MockMesh(faces=[[0, 1, 2], [1, 2, 3], [4, 5, 6], [5, 6, 7]])
        graphs = build_dual_graph(mesh)
        self.assertEqual(len(graphs), 2)
        self.assertEqual(graphs[0].num_nodes(), 2)
        self.assertEqual(graphs[1].num_nodes(), 2)

    def test_bfs_dfs_on_component(self):
        mesh = MockMesh(vertices=np.zeros((4, 3)), faces=[[0, 1, 2], [1, 2, 3]])
        graphs = build_vertex_vertex_graph(mesh)
        self.assertEqual(len(graphs), 1)
        graph = graphs[0]
        
        bfs_tree = graph.bfs_tree(0)
        self.assertEqual(len(bfs_tree), 3)
        
        dfs_tree = graph.dfs_tree(0)
        self.assertEqual(len(dfs_tree), 3)

if __name__ == "__main__":
    unittest.main()
