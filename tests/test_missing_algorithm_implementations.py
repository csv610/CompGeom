import numpy as np
import pytest

from compgeom.mesh.algorithms.matroid import (
    GraphicMatroid,
    matroid_intersection,
    matroid_union,
)
from compgeom.mesh.surface.neural_reconstruction import NeuralDualContourer
from compgeom.mesh.volume.gaussian_splatting import GaussianSplatRenderer


def test_graphic_matroid_rank_includes_isolated_vertices_and_finds_cycle():
    graph = GraphicMatroid([(0, 1), (1, 2), (2, 0)], num_vertices=4)
    assert graph.rank({0, 1, 2}) == 2
    assert graph.find_circuit({0, 1}, 2) == {0, 1, 2}
    assert graph.circuits() == [{0, 1, 2}]


def test_matroid_union_and_intersection_are_independence_oracles():
    first = GraphicMatroid([(0, 1), (1, 2)], num_vertices=3)
    second = GraphicMatroid([(0, 1), (1, 2)], num_vertices=3)
    union = matroid_union(first, second)
    intersection = matroid_intersection(first, second)
    assert union.is_independent({0, 1})
    assert intersection.is_independent({0, 1})
    assert not intersection.is_independent({0, 1, 2})


def test_gaussian_renderer_projects_and_blends_a_visible_splat():
    renderer = GaussianSplatRenderer(
        np.array([[0.0, 0.0, 1.0]]),
        np.zeros((1, 3)),
        np.array([[0.0, 0.0, 0.0, 2.0]]),  # deliberately non-unit
        np.array([[1.0]]),
        np.array([[1.0, 0.0, 0.0]]),
    )
    image = renderer.render(np.eye(4), np.eye(4), 9, 9)
    assert image.shape == (9, 9, 3)
    assert image[..., 0].max() > 0.0
    assert np.all(image[..., 1:] == 0.0)


def test_gaussian_renderer_rejects_mismatched_shapes():
    with pytest.raises(ValueError, match="scales"):
        GaussianSplatRenderer(
            np.zeros((1, 3)), np.zeros((2, 3)), np.zeros((1, 4)),
            np.ones((1, 1)), np.ones((1, 3))
        )


def test_neural_dual_contouring_adds_two_triangles_for_complete_quad():
    faces = []
    cells = {
        (0, -1, -1): 0, (0, 0, -1): 1,
        (0, 0, 0): 2, (0, -1, 0): 3,
    }
    NeuralDualContourer(lambda points: np.zeros((len(points), 1)))._add_quad_from_edge(
        0, 0, 0, 0, cells, faces
    )
    assert faces == [(0, 1, 2), (0, 2, 3)]


def test_neural_dual_contouring_skips_boundary_quad_with_missing_cell():
    faces = []
    NeuralDualContourer(lambda points: np.zeros((len(points), 1)))._add_quad_from_edge(
        0, 0, 0, 0, {}, faces
    )
    assert faces == []
