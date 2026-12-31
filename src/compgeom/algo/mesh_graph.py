
from typing import Any, Dict, List, Optional, Set, Tuple, Union
import numpy as np
from collections import defaultdict, deque

class MeshGraph:
    """
    A class representing a graph derived from a mesh.
    Exposes nodes as indices and edges as pairs of indices.
    """
    def __init__(self, nodes: List[int], adj: Dict[int, Set[int]], is_dual: bool = False):
        self._nodes = nodes
        self._adj = adj
        self.is_dual = is_dual

    @property
    def nodes(self) -> List[int]:
        """Returns the list of node indices in the graph."""
        return self._nodes

    @property
    def edges(self) -> List[Tuple[int, int]]:
        """Returns the list of unique edges (u, v) in the graph, where u < v."""
        edge_list = []
        for u, neighbors in self._adj.items():
            for v in neighbors:
                if u < v:
                    edge_list.append((u, v))
        return edge_list

    def neighbors(self, node: int) -> Set[int]:
        """Returns the set of neighbor indices for a given node."""
        return self._adj.get(node, set())

    def degree(self, node: int) -> int:
        """Returns the number of edges connected to the node."""
        return len(self.neighbors(node))

    def num_nodes(self) -> int:
        """Returns the total number of nodes."""
        return len(self._nodes)

    def num_edges(self) -> int:
        """Returns the total number of unique edges."""
        count = sum(len(neighbors) for neighbors in self._adj.values())
        return count // 2

    def bfs_tree(self, start_node: int) -> List[Tuple[int, int]]:
        """
        Computes a Breadth-First Search tree starting from start_node.

        Note: If the graph is disconnected, this only returns the tree 
        for the connected component containing start_node.

        Returns:
            A list of edges (u, v) representing the BFS tree.
        """
        if start_node not in self._adj:
            # Check if it's in nodes but just has no neighbors
            if any(n == start_node for n in self._nodes):
                return []
            raise ValueError(f"Start node {start_node} not in graph")

        tree_edges = []
        visited = {start_node}
        queue = deque([start_node])

        while queue:
            u = queue.popleft()
            # Sort neighbors for deterministic output
            for v in sorted(list(self.neighbors(u))):
                if v not in visited:
                    visited.add(v)
                    tree_edges.append((u, v))
                    queue.append(v)

        return tree_edges

    def dfs_tree(self, start_node: int) -> List[Tuple[int, int]]:
        """
        Computes a Depth-First Search tree starting from start_node.
        
        Returns:
            A list of edges (u, v) representing the DFS tree.
        """
        if start_node not in self._adj:
            if any(n == start_node for n in self._nodes):
                return []
            raise ValueError(f"Start node {start_node} not in graph")

        tree_edges = []
        visited = {start_node}
        stack = [start_node]

        # Iterative DFS using a stack
        while stack:
            u = stack[-1]
            found_neighbor = False
            # Sort neighbors for deterministic traversal
            for v in sorted(list(self.neighbors(u))):
                if v not in visited:
                    visited.add(v)
                    tree_edges.append((u, v))
                    stack.append(v)
                    found_neighbor = True
                    break
            
            if not found_neighbor:
                stack.pop()
        
        return tree_edges

def find_connected_components(nodes: List[int], adj: Dict[int, Set[int]]) -> List[List[int]]:
    """
    Finds all connected components in a graph.
    
    Args:
        nodes: List of node indices.
        adj: Adjacency dictionary.
        
    Returns:
        A list of lists, where each sublist contains node indices of a component.
    """
    visited = set()
    components = []
    # Sort nodes for deterministic component order
    for node in sorted(nodes):
        if node not in visited:
            component = []
            queue = deque([node])
            visited.add(node)
            while queue:
                u = queue.popleft()
                component.append(u)
                # Sort neighbors for deterministic traversal within component
                for v in sorted(list(adj.get(u, set()))):
                    if v not in visited:
                        visited.add(v)
                        queue.append(v)
            components.append(sorted(component))
    return components

def build_vertex_vertex_graph(mesh: Any) -> List[MeshGraph]:
    """
    Creates vertex-vertex graphs from a given Mesh object.
    
    Returns:
        A list of MeshGraph objects, one for each connected component.
    """
    if hasattr(mesh, 'topology'):
        topo = mesh.topology
        num_vertices = len(mesh.vertices)
        all_nodes = list(range(num_vertices))
        all_adj = {i: topo.vertex_neighbors(i) for i in range(num_vertices)}
    else:
        # Fallback for objects that look like Mesh but don't have .topology
        vertices = mesh.vertices
        faces = getattr(mesh, 'faces', [])
        cells = getattr(mesh, 'cells', [])
        
        num_vertices = len(vertices)
        all_nodes = list(range(num_vertices))
        all_adj = defaultdict(set)
        for i in all_nodes:
            all_adj[i] = set()
            
        elements = []
        if cells:
            elements = [c.v_indices if hasattr(c, 'v_indices') else c for c in cells]
        elif faces:
            elements = [f.v_indices if hasattr(f, 'v_indices') else f for f in faces]
            
        for element in elements:
            n = len(element)
            if n == 4 and cells: # Tetra
                edges = [(element[0], element[1]), (element[0], element[2]), (element[0], element[3]),
                         (element[1], element[2]), (element[1], element[3]), (element[2], element[3])]
            elif n == 8 and cells: # Hex
                v = element
                edges = [
                    (v[0], v[1]), (v[1], v[2]), (v[2], v[3]), (v[3], v[0]),
                    (v[4], v[5]), (v[5], v[6]), (v[6], v[7]), (v[7], v[4]),
                    (v[0], v[4]), (v[1], v[5]), (v[2], v[6]), (v[3], v[7]),
                ]
            else:
                edges = [(element[i], element[(i + 1) % n]) for i in range(n)]
                
            for u, v in edges:
                all_adj[u].add(v)
                all_adj[v].add(u)
        all_adj = dict(all_adj)

    # Split into connected components
    component_nodes_list = find_connected_components(all_nodes, all_adj)
    return [
        MeshGraph(comp_nodes, {n: all_adj[n] for n in comp_nodes}, is_dual=False)
        for comp_nodes in component_nodes_list
    ]

def build_face_dual_graph(mesh: Any) -> List[MeshGraph]:
    """
    Creates dual graphs for a surface mesh (face-face connectivity).
    
    Returns:
        A list of MeshGraph objects, one for each connected component.
    """
    if hasattr(mesh, 'topology'):
        topo = mesh.topology
        num_faces = len(mesh.faces)
        all_nodes = list(range(num_faces))
        all_adj = {i: topo.shared_edge_neighbors(i) for i in range(num_faces)}
    else:
        faces = [f.v_indices if hasattr(f, 'v_indices') else f for f in mesh.faces]
        num_faces = len(faces)
        all_nodes = list(range(num_faces))
        all_adj = defaultdict(set)
        for i in all_nodes:
            all_adj[i] = set()
            
        edge_to_faces = defaultdict(list)
        for f_idx, face in enumerate(faces):
            n = len(face)
            for i in range(n):
                v1, v2 = face[i], face[(i + 1) % n]
                edge = tuple(sorted((v1, v2)))
                edge_to_faces[edge].append(f_idx)
                
        for adj_faces in edge_to_faces.values():
            if len(adj_faces) > 1:
                for i in range(len(adj_faces)):
                    for j in range(i + 1, len(adj_faces)):
                        f1, f2 = adj_faces[i], adj_faces[j]
                        all_adj[f1].add(f2)
                        all_adj[f2].add(f1)
        all_adj = dict(all_adj)

    component_nodes_list = find_connected_components(all_nodes, all_adj)
    return [
        MeshGraph(comp_nodes, {n: all_adj[n] for n in comp_nodes}, is_dual=True)
        for comp_nodes in component_nodes_list
    ]

def build_cell_dual_graph(mesh: Any) -> List[MeshGraph]:
    """
    Creates dual graphs for a volume mesh (cell-cell connectivity via shared faces).
    
    Returns:
        A list of MeshGraph objects, one for each connected component.
    """
    cells = [c.v_indices if hasattr(c, 'v_indices') else c for c in mesh.cells]
    num_cells = len(cells)
    all_nodes = list(range(num_cells))
    all_adj = defaultdict(set)
    for i in all_nodes:
        all_adj[i] = set()
        
    face_to_cells = defaultdict(list)
    for c_idx, cell in enumerate(cells):
        n = len(cell)
        cell_faces = []
        if n == 4: # Tetra
            cell_faces = [
                tuple(sorted((cell[0], cell[1], cell[2]))),
                tuple(sorted((cell[0], cell[1], cell[3]))),
                tuple(sorted((cell[0], cell[2], cell[3]))),
                tuple(sorted((cell[1], cell[2], cell[3])))
            ]
        elif n == 8: # Hex
            cell_faces = [
                tuple(sorted((cell[0], cell[3], cell[2], cell[1]))),
                tuple(sorted((cell[4], cell[5], cell[6], cell[7]))),
                tuple(sorted((cell[0], cell[1], cell[5], cell[4]))),
                tuple(sorted((cell[1], cell[2], cell[6], cell[5]))),
                tuple(sorted((cell[2], cell[3], cell[7], cell[6]))),
                tuple(sorted((cell[3], cell[0], cell[4], cell[7])))
            ]
        else:
            pass

        for face in cell_faces:
            face_to_cells[face].append(c_idx)
            
    for adj_cells in face_to_cells.values():
        if len(adj_cells) > 1:
            for i in range(len(adj_cells)):
                for j in range(i + 1, len(adj_cells)):
                    c1, c2 = adj_cells[i], adj_cells[j]
                    all_adj[c1].add(c2)
                    all_adj[c2].add(c1)
                    
    all_adj = dict(all_adj)
    component_nodes_list = find_connected_components(all_nodes, all_adj)
    return [
        MeshGraph(comp_nodes, {n: all_adj[n] for n in comp_nodes}, is_dual=True)
        for comp_nodes in component_nodes_list
    ]

def build_dual_graph(mesh: Any) -> List[MeshGraph]:
    """
    Unified interface for building dual graphs from a Mesh object.
    
    Returns:
        A list of MeshGraph objects, one for each connected component.
    """
    is_volume = False
    if hasattr(mesh, 'cells') and len(mesh.cells) > 0:
        is_volume = True
    elif hasattr(mesh, 'num_cells') and mesh.num_cells() > 0:
        is_volume = True

    if is_volume:
        return build_cell_dual_graph(mesh)
    else:
        return build_face_dual_graph(mesh)
