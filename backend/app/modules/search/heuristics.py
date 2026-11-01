"""
Admissible heuristic functions for A* campus pathfinding.
Computes scaled Euclidean distance guaranteed not to overestimate true cost (design.md §6.6).
"""

import math
from typing import Tuple
from app.modules.search.graph import CampusGraph


def euclidean_distance(p1: Tuple[float, float], p2: Tuple[float, float]) -> float:
    """
    Purpose : Compute straight-line Euclidean distance between two 2D points.
    Inputs  : p1 (tuple), p2 (tuple): Coordinate pairs (x, y).
    Returns : float: Straight-line distance.
    Raises  : None.
    """
    return math.sqrt((p2[0] - p1[0]) ** 2 + (p2[1] - p1[1]) ** 2)


def compute_admissibility_scale(graph: CampusGraph) -> float:
    """
    Purpose : Compute scale factor k = min(weight / euclidean_dist) across all edges.
    Inputs  : graph (CampusGraph): Campus graph with nodes and weighted edges.
    Returns : float: Scale factor k > 0 ensuring h(u, v) <= w(u, v).
    Raises  : ValueError if graph has no edges.
    """
    min_ratio = float("inf")
    for u, neighbors in graph.adj.items():
        coord_u = graph.nodes[u]
        for v, weight in neighbors:
            coord_v = graph.nodes[v]
            dist = euclidean_distance(coord_u, coord_v)
            if dist > 0:
                ratio = weight / dist
                if ratio < min_ratio:
                    min_ratio = ratio

    if min_ratio == float("inf"):
        return 1.0
    return min_ratio


class ScaledEuclideanHeuristic:
    """
    Admissible and consistent Euclidean heuristic scaled by minimum edge ratio.
    """

    def __init__(self, graph: CampusGraph) -> None:
        """
        Purpose : Pre-compute admissibility scale factor for campus graph.
        Inputs  : graph (CampusGraph): Graph instance.
        Returns : None.
        Raises  : None.
        """
        self.graph = graph
        self.scale_factor = compute_admissibility_scale(graph)

    def __call__(self, current_node: str, goal_node: str) -> float:
        """
        Purpose : Estimate cost from current_node to goal_node.
        Inputs  : current_node (str), goal_node (str): Node identifiers.
        Returns : float: Estimated cost h(n) <= h*(n).
        Raises  : LocationNotFound if either node is unknown.
        """
        if current_node == goal_node:
            return 0.0
        p1 = self.graph.coordinates(current_node)
        p2 = self.graph.coordinates(goal_node)
        raw_dist = euclidean_distance(p1, p2)
        return self.scale_factor * raw_dist

