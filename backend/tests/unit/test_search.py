"""
Unit tests for Search & Navigation module (BFS, UCS, A*, heuristics, campus graph).
Validates path correctness, cost optimality, and admissibility.
"""

from pathlib import Path
import pytest
from app.core.exceptions import LocationNotFound
from app.modules.search.graph import CampusGraph
from app.modules.search.heuristics import ScaledEuclideanHeuristic, compute_admissibility_scale
from app.modules.search.bfs import bfs_search
from app.modules.search.ucs import ucs_search
from app.modules.search.astar import astar_search
from app.modules.search.service import SearchService


@pytest.fixture
def campus_graph() -> CampusGraph:
    """Fixture providing loaded 13-node campus graph."""
    graph_path = Path(__file__).resolve().parent.parent.parent / "app" / "data" / "campus_graph.json"
    return CampusGraph.from_json(graph_path)


def test_campus_graph_nodes_and_edges(campus_graph: CampusGraph):
    """Verify graph has 13 nodes and all required connections."""
    assert len(campus_graph.nodes) == 13
    assert "Main_Gate" in campus_graph.nodes
    assert "AI_Lab" in campus_graph.nodes
    assert "Hostel" in campus_graph.nodes

    # Check undirected symmetry
    mg_neighbors = [v for v, _ in campus_graph.neighbors("Main_Gate")]
    assert "Parking" in mg_neighbors
    parking_neighbors = [v for v, _ in campus_graph.neighbors("Parking")]
    assert "Main_Gate" in parking_neighbors


def test_heuristic_admissibility_scale(campus_graph: CampusGraph):
    """Verify scale factor k is positive and guarantees h(u,v) <= w(u,v)."""
    k = compute_admissibility_scale(campus_graph)
    assert k > 0.0

    heuristic = ScaledEuclideanHeuristic(campus_graph)
    # Check on all edges that h(u, v) <= w
    for u, neighbors in campus_graph.adj.items():
        for v, weight in neighbors:
            h_val = heuristic(u, v)
            assert h_val <= weight + 1e-6, f"Heuristic overestimates on edge {u}->{v}"


def test_bfs_unweighted_path(campus_graph: CampusGraph):
    """Verify BFS finds path with minimum hops."""
    found, path, hops, expanded = bfs_search(campus_graph, "Hostel", "Main_Gate")
    assert found is True
    # Hostel -> Main_Gate is a direct edge (weight 5, but 1 hop!)
    assert path == ["Hostel", "Main_Gate"]
    assert hops == 1.0


def test_astar_optimal_path(campus_graph: CampusGraph):
    """Verify A* finds the true least-cost weighted path."""
    heuristic = ScaledEuclideanHeuristic(campus_graph)
    # Hostel -> Library:
    # Option A: Hostel -> Cafeteria (2) -> Library (2) = 4
    # Option B: Hostel -> Main_Gate (5) -> ... = >5
    found, path, cost, expanded = astar_search(campus_graph, "Hostel", "Library", heuristic)
    assert found is True
    assert path == ["Hostel", "Cafeteria", "Library"]
    assert cost == 4.0


def test_ucs_finds_same_optimal_cost_as_astar(campus_graph: CampusGraph):
    """Verify UCS and A* reach identical total costs."""
    heuristic = ScaledEuclideanHeuristic(campus_graph)
    found_ucs, path_ucs, cost_ucs, _ = ucs_search(campus_graph, "Hostel", "AI_Lab")
    found_astar, path_astar, cost_astar, _ = astar_search(
        campus_graph, "Hostel", "AI_Lab", heuristic
    )

    assert found_ucs is True
    assert found_astar is True
    assert cost_ucs == cost_astar


def test_search_service_route(campus_graph: CampusGraph):
    """Verify SearchService returns structured NavigationResult."""
    service = SearchService(campus_graph)
    result = service.find_route("Hostel", "Library", graph_mode="weighted")

    assert result.found is True
    assert result.algorithm_used == "A*"
    assert result.path == ["Hostel", "Cafeteria", "Library"]
    assert result.total_cost == 4.0
    assert result.hops == 2
    assert len(result.coordinates) == 3


def test_search_service_invalid_location(campus_graph: CampusGraph):
    """Verify LocationNotFound is raised for unknown nodes."""
    service = SearchService(campus_graph)
    with pytest.raises(LocationNotFound):
        service.find_route("Unknown_Building", "Library")

