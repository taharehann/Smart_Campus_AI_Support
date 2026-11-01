"""
Breadth-First Search (BFS) for unweighted campus graph navigation.
Explores campus nodes level by level to find paths with minimal hop count (design.md §6.6).
"""

from collections import deque
from typing import Tuple, List
from app.modules.search.graph import CampusGraph


def bfs_search(
    graph: CampusGraph, origin: str, destination: str
) -> Tuple[bool, List[str], float, int]:
    """
    Purpose : Compute unweighted shortest path (minimum hops) using Breadth-First Search.
    Inputs  : graph (CampusGraph): Graph instance; origin (str): Start node; destination (str): Goal node.
    Returns : tuple: (found: bool, path: list[str], hop_cost: float, nodes_expanded: int).
    Raises  : LocationNotFound if origin or destination is not in graph.
    """
    if origin == destination:
        return True, [origin], 0.0, 1

    visited = {origin}
    queue = deque([(origin, [origin])])
    nodes_expanded = 0

    while queue:
        current, path = queue.popleft()
        nodes_expanded += 1

        for neighbor, _ in graph.neighbors(current):
            if neighbor == destination:
                return True, path + [neighbor], float(len(path)), nodes_expanded + 1

            if neighbor not in visited:
                visited.add(neighbor)
                queue.append((neighbor, path + [neighbor]))

    return False, [], 0.0, nodes_expanded

