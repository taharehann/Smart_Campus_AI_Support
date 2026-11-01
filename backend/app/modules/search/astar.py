"""
A* Search algorithm for weighted campus graph navigation.
Combines exact cumulative cost g(n) with admissible heuristic h(n) (design.md §6.6).
"""

import heapq
from typing import Tuple, List, Dict
from app.modules.search.graph import CampusGraph
from app.modules.search.heuristics import ScaledEuclideanHeuristic


def astar_search(
    graph: CampusGraph,
    origin: str,
    destination: str,
    heuristic: ScaledEuclideanHeuristic,
) -> Tuple[bool, List[str], float, int]:
    """
    Purpose : Compute least-cost path on weighted campus graph using A* Search with admissible heuristic.
    Inputs  : graph (CampusGraph): Graph instance; origin (str): Start node; destination (str): Goal node;
              heuristic (ScaledEuclideanHeuristic): Admissible distance estimator.
    Returns : tuple: (found: bool, path: list[str], total_cost: float, nodes_expanded: int).
    Raises  : LocationNotFound if origin or destination is not in graph.
    """
    if origin == destination:
        return True, [origin], 0.0, 1

    counter = 0
    start_h = heuristic(origin, destination)
    # Priority queue stores: (f_score, g_score, counter, current_node, path)
    pq = [(start_h, 0.0, counter, origin, [origin])]
    g_scores: Dict[str, float] = {origin: 0.0}
    nodes_expanded = 0

    while pq:
        f_score, g_cost, _, current, path = heapq.heappop(pq)
        nodes_expanded += 1

        if current == destination:
            return True, path, round(g_cost, 2), nodes_expanded

        if g_cost > g_scores.get(current, float("inf")):
            continue

        for neighbor, weight in graph.neighbors(current):
            tentative_g = g_cost + weight
            if tentative_g < g_scores.get(neighbor, float("inf")):
                g_scores[neighbor] = tentative_g
                h_val = heuristic(neighbor, destination)
                f_val = tentative_g + h_val
                counter += 1
                heapq.heappush(pq, (f_val, tentative_g, counter, neighbor, path + [neighbor]))

    return False, [], 0.0, nodes_expanded

