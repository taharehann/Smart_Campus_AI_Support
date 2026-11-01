"""
Campus Search Service implementing SearchPort.
Orchestrates BFS, UCS, and A* pathfinding and formats NavigationResult schemas (design.md §6.6).
"""

from typing import Optional, List
from app.core.ports import SearchPort
from app.core.exceptions import LocationNotFound
from app.schemas.navigation import NavigationResult
from app.modules.search.graph import CampusGraph
from app.modules.search.heuristics import ScaledEuclideanHeuristic
from app.modules.search.bfs import bfs_search
from app.modules.search.ucs import ucs_search
from app.modules.search.astar import astar_search


class SearchService(SearchPort):
    """
    Search and navigation service executing campus graph pathfinding algorithms.
    """

    def __init__(self, graph: CampusGraph) -> None:
        """
        Purpose : Initialize SearchService with a loaded CampusGraph and heuristic estimator.
        Inputs  : graph (CampusGraph): The populated campus graph.
        Returns : None.
        Raises  : None.
        """
        self.graph = graph
        self.heuristic = ScaledEuclideanHeuristic(graph)

    def find_route(
        self,
        origin: str,
        destination: str,
        graph_mode: str = "weighted",
        algorithm_preference: Optional[str] = "A*",
    ) -> NavigationResult:
        """
        Purpose : Compute the optimal campus route between origin and destination.
        Inputs  : origin (str): Starting location ID; destination (str): Target location ID;
                  graph_mode (str): "weighted" or "unweighted"; algorithm_preference (str): Preferred search algorithm.
        Returns : NavigationResult containing path sequence, cost, hops, nodes expanded, and coordinates.
        Raises  : LocationNotFound if origin or destination is not in the campus graph.
        """
        if origin not in self.graph.nodes:
            raise LocationNotFound(f"Origin location '{origin}' not found in campus map")
        if destination not in self.graph.nodes:
            raise LocationNotFound(f"Destination location '{destination}' not found in campus map")

        algo = algorithm_preference or ("BFS" if graph_mode == "unweighted" else "A*")
        reason = ""

        if graph_mode == "unweighted" or algo == "BFS":
            algo = "BFS"
            found, path, total_cost, expanded = bfs_search(self.graph, origin, destination)
            reason = "unweighted graph mode or BFS explicitly requested; minimizes hop count"
        elif algo == "A*":
            found, path, total_cost, expanded = astar_search(
                self.graph, origin, destination, self.heuristic
            )
            reason = "weighted graph with admissible scaled Euclidean heuristic (guaranteed optimal)"
        else:
            algo = "UCS"
            found, path, total_cost, expanded = ucs_search(self.graph, origin, destination)
            reason = "weighted graph without heuristic (Dijkstra / UCS)"

        coords: List[List[float]] = [
            [float(c) for c in self.graph.coordinates(node)] for node in path
        ]

        hops = max(0, len(path) - 1) if found else 0

        return NavigationResult(
            found=found,
            algorithm_used=algo,
            reason=reason,
            path=path,
            total_cost=total_cost,
            hops=hops,
            nodes_expanded=expanded,
            coordinates=coords,
        )

