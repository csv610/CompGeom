
import numpy as np
from collections import defaultdict
from typing import List, Tuple

def detect_sharp_edges(
    vertices: np.ndarray, 
    faces: np.ndarray, 
    threshold_degrees: float = 30.0,
    include_boundaries: bool = True
) -> List[Tuple[int, int]]:
    """
    Detect sharp edges in a triangle mesh based on the dihedral angle between adjacent faces.
    
    Args:
        vertices: Nx3 array of vertex positions.
        faces: Mx3 array of vertex indices.
        threshold_degrees: Angle threshold in degrees. Edges with dihedral angle 
                           greater than this are considered sharp.
        include_boundaries: Whether to treat boundary edges (edges with only one 
                            adjacent face) as sharp edges.
                            
    Returns:
        A list of tuples (v1, v2) representing the sharp edges.
    """
    # 1. Compute face normals
    v0 = vertices[faces[:, 0]]
    v1 = vertices[faces[:, 1]]
    v2 = vertices[faces[:, 2]]
    
    # Vectorized normal calculation
    face_normals = np.cross(v1 - v0, v2 - v0)
    norms = np.linalg.norm(face_normals, axis=1)
    face_normals /= (norms[:, np.newaxis] + 1e-12)
    
    # 2. Map edges to adjacent faces
    # Use a dictionary to store face indices for each edge (v_min, v_max)
    edge_to_faces = defaultdict(list)
    for f_idx, face in enumerate(faces):
        # Each face has 3 edges
        edges = [
            tuple(sorted((face[0], face[1]))),
            tuple(sorted((face[1], face[2]))),
            tuple(sorted((face[2], face[0])))
        ]
        for edge in edges:
            edge_to_faces[edge].append(f_idx)
            
    # 3. Identify sharp and boundary edges
    sharp_edges = []
    cos_threshold = np.cos(np.radians(threshold_degrees))
    
    # Collect internal edges for vectorized dot product
    internal_edges = []
    internal_face_pairs = []
    
    for edge, adj_faces in edge_to_faces.items():
        if len(adj_faces) == 2:
            internal_edges.append(edge)
            internal_face_pairs.append(adj_faces)
        elif len(adj_faces) == 1 and include_boundaries:
            # Boundary edges are effectively infinitely sharp
            sharp_edges.append(edge)
            
    # 4. Vectorized dihedral angle check for internal edges
    if internal_face_pairs:
        pairs = np.array(internal_face_pairs)
        n1 = face_normals[pairs[:, 0]]
        n2 = face_normals[pairs[:, 1]]
        
        # Dihedral angle cos(theta) = dot(n1, n2)
        dots = np.sum(n1 * n2, axis=1)
        
        # If dot product is less than cos(threshold), the angle is greater than threshold
        is_sharp = dots < cos_threshold
        
        for i, sharp in enumerate(is_sharp):
            if sharp:
                sharp_edges.append(internal_edges[i])
                
    return sharp_edges

def detect_ridges_and_valleys(
    vertices: np.ndarray, 
    faces: np.ndarray, 
    threshold_degrees: float = 20.0
) -> Tuple[List[Tuple[int, int]], List[Tuple[int, int]]]:
    """
    Detect ridges (convex sharp edges) and valleys (concave sharp edges).
    
    A ridge is an edge where the surface 'folds' outwards.
    A valley is an edge where the surface 'folds' inwards.
    """
    v0 = vertices[faces[:, 0]]
    v1 = vertices[faces[:, 1]]
    v2 = vertices[faces[:, 2]]
    
    face_normals = np.cross(v1 - v0, v2 - v0)
    face_normals /= (np.linalg.norm(face_normals, axis=1)[:, np.newaxis] + 1e-12)
    
    # Map edges to faces AND store the 'opposite' vertex for orientation check
    # edge -> [(face_idx, opposite_vertex_idx), ...]
    edge_to_info = defaultdict(list)
    for f_idx, face in enumerate(faces):
        for i in range(3):
            v_start, v_end = face[i], face[(i+1)%3]
            v_opp = face[(i+2)%3]
            edge = tuple(sorted((v_start, v_end)))
            edge_to_info[edge].append((f_idx, v_opp))
            
    ridges = []
    valleys = []
    cos_threshold = np.cos(np.radians(threshold_degrees))
    
    for edge, infos in edge_to_info.items():
        if len(infos) != 2:
            continue
            
        f1_idx, v1_opp = infos[0]
        f2_idx, v2_opp = infos[1]
        
        n1 = face_normals[f1_idx]
        n2 = face_normals[f2_idx]
        
        dot = np.dot(n1, n2)
        if dot < cos_threshold:
            # It's a sharp edge. Now check if it's convex or concave.
            # Vector from a point on the edge to the opposite vertex in face 2
            edge_mid = (vertices[edge[0]] + vertices[edge[1]]) / 2.0
            vec_to_opp = vertices[v2_opp] - edge_mid
            
            # If vec_to_opp is 'behind' face 1 (dot with n1 is negative), 
            # then the surface is bending 'away' from the normal -> Convex (Ridge)
            if np.dot(n1, vec_to_opp) < 0:
                ridges.append(edge)
            else:
                valleys.append(edge)
                
    return ridges, valleys
