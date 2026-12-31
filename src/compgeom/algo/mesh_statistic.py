
import numpy as np
import argparse
import sys
import os

def load_off(file_path):
    """Load an OFF file and return vertices and faces."""
    with open(file_path, 'r') as f:
        lines = f.readlines()
    
    # Strip whitespace and comments
    lines = [line.strip() for line in lines if line.strip() and not line.strip().startswith('#')]
    
    if lines[0].upper() != 'OFF':
        # Some OFF files have OFF and N V F on the same line or separate
        if lines[0].upper().startswith('OFF'):
            header = lines[0][3:].split()
            if len(header) >= 3:
                n_verts, n_faces, _ = map(int, header)
                start_idx = 1
            else:
                n_verts, n_faces, _ = map(int, lines[1].split())
                start_idx = 2
        else:
            raise ValueError("Not a valid OFF file")
    else:
        n_verts, n_faces, _ = map(int, lines[1].split())
        start_idx = 2
        
    vertices = np.array([list(map(float, l.split())) for l in lines[start_idx:start_idx+n_verts]])
    faces = []
    for l in lines[start_idx+n_verts:start_idx+n_verts+n_faces]:
        parts = list(map(int, l.split()))
        faces.append(parts[1:1+parts[0]])
    
    return vertices, faces

def compute_statistics(data, bins=10):
    """Compute min, max, average and histogram."""
    if len(data) == 0:
        return None
    
    stats = {
        'min': np.min(data),
        'max': np.max(data),
        'avg': np.mean(data),
        'std': np.std(data),
        'count': len(data)
    }
    
    counts, bin_edges = np.histogram(data, bins=bins)
    stats['histogram'] = (counts, bin_edges)
    return stats

def print_stats(name, stats):
    """Print statistics in a nice format with ASCII histogram."""
    if stats is None:
        print(f"\n{name}: No data available.")
        return

    print(f"\n{'='*20} {name} Statistics {'='*20}")
    print(f"Count:   {stats['count']}")
    print(f"Min:     {stats['min']:.6f}")
    print(f"Max:     {stats['max']:.6f}")
    print(f"Average: {stats['avg']:.6f}")
    print(f"Std Dev: {stats['std']:.6f}")
    
    print("\nHistogram:")
    counts, edges = stats['histogram']
    max_count = np.max(counts) if np.max(counts) > 0 else 1
    width = 40
    
    for i in range(len(counts)):
        bar = '#' * int(counts[i] / max_count * width)
        print(f"[{edges[i]:8.4f}, {edges[i+1]:8.4f}]: {counts[i]:5} {bar}")

class MeshAnalyzer:
    def __init__(self, vertices, faces):
        self.vertices = np.array(vertices)
        self.faces = faces # List of lists (can be triangles, quads, etc.)

    def get_edge_lengths(self):
        edges = set()
        for face in self.faces:
            for i in range(len(face)):
                v1, v2 = face[i], face[(i+1)%len(face)]
                edges.add(tuple(sorted((v1, v2))))
        
        lengths = []
        for v1_idx, v2_idx in edges:
            v1, v2 = self.vertices[v1_idx], self.vertices[v2_idx]
            lengths.append(np.linalg.norm(v1 - v2))
        return np.array(lengths)

    def get_face_areas(self):
        areas = []
        for face in self.faces:
            if len(face) < 3:
                continue
            # For polygons, we can split into triangles from vertex 0
            v0 = self.vertices[face[0]]
            area = 0.0
            for i in range(1, len(face) - 1):
                v1 = self.vertices[face[i]]
                v2 = self.vertices[face[i+1]]
                # Area of triangle (v0, v1, v2)
                area += 0.5 * np.linalg.norm(np.cross(v1 - v0, v2 - v0))
            areas.append(area)
        return np.array(areas)

    def get_cell_volumes(self):
        """
        Estimate volume. For closed 2D surfaces in 3D, this is the signed volume.
        If it's a tetrahedral mesh (all faces have 4 vertices? No, OFF is surface).
        Assuming the user might mean signed volume of a closed surface or 
        actual 3D cell volumes if faces were actually tetrahedra.
        Standard OFF is surface. We'll compute the signed volume of the closed surface.
        """
        volume = 0.0
        for face in self.faces:
            if len(face) < 3: continue
            v0 = self.vertices[face[0]]
            for i in range(1, len(face) - 1):
                v1 = self.vertices[face[i]]
                v2 = self.vertices[face[i+1]]
                # Signed volume of tetrahedron (Origin, v0, v1, v2)
                volume += np.dot(v0, np.cross(v1, v2)) / 6.0
        return np.array([abs(volume)]) # Total volume for surface meshes

def main():
    parser = argparse.ArgumentParser(description="Calculate mesh statistics from an OFF file.")
    parser.add_argument("input", help="Path to the input OFF file.")
    parser.add_argument("--bins", type=int, default=10, help="Number of bins for histograms.")
    
    args = parser.parse_args()
    
    if not os.path.exists(args.input):
        print(f"Error: File '{args.input}' not found.")
        sys.exit(1)
        
    try:
        verts, faces = load_off(args.input)
        analyzer = MeshAnalyzer(verts, faces)
        
        edge_lengths = analyzer.get_edge_lengths()
        face_areas = analyzer.get_face_areas()
        
        print_stats("Edge Length", compute_statistics(edge_lengths, bins=args.bins))
        print_stats("Face Area", compute_statistics(face_areas, bins=args.bins))
        
        # Signed volume only makes sense if the mesh is a closed surface
        # For general 3D meshes (Tetrahedral), the OFF format might be used differently,
        # but standard OFF is surface.
        vol = analyzer.get_cell_volumes()
        if vol[0] > 1e-12:
            print(f"\nTotal Signed Volume (Closed Surface): {vol[0]:.6f}")

    except Exception as e:
        print(f"Error processing mesh: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
