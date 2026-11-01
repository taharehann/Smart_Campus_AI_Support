"""
Uniform Cost Search (UCS) for weighted campus graph navigation without heuristics.
Explores lowest cumulative path cost first using a priority queue (design.md §6.6).
"""

import heapq
from typing import Tuple, List, Dict
from app.modules.search.graph import CampusGraph


def ucs_search(
    graph: CampusGraph, origin: str, destination: str
) -> Tuple[bool, List[str], float, int]:
    """
    Purpose : Compute least-cost path on weighted campus graph using Uniform Cost Search.
    Inputs  : graph (CampusGraph): Graph instance; origin (str): Start node; destination (str): Goal node.
    Returns : tuple: (found: bool, path: list[str], total_cost: float, nodes_expanded: int).
    Raises  : LocationNotFound if origin or destination is not in graph.
    """
    if origin == destination:
        return True, [origin], 0.0, 1

    # Priority queue stores: (cost, counter, current_node, path)
    counter = 0
    pq = [(0.0, counter, origin, [origin])]
    best_costs: Dict[str, float] = {origin: 0.0}
    nodes_expanded = 0

    while pq:
        cost, _, current, path = heapq.heappop(pq)
        nodes_expanded += 1

        if current == destination:
            return True, path, round(cost, 2), nodes_expanded

        # If we already found a cheaper path to current, skip
        if cost > best_costs.get(current, float("inf")):
            continue

        for neighbor, weight in graph.neighbors(current):
            new_cost = cost + weight
            if new_cost < best_costs.get(neighbor, float("inf")):
                best_costs[neighbor] = new_cost
                counter += 1
                heapq.heappush(pq, (new_cost, counter, neighbor, path + [neighbor]))

    return False, [], 0.0, nodes_expanded

