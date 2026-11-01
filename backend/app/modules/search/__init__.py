"""
Search and navigation module for CampusAI.
Implements BFS, UCS, and A* pathfinding over the 13-node campus graph.
"""

from app.modules.search.graph import CampusGraph
from app.modules.search.heuristics import ScaledEuclideanHeuristic
from app.modules.search.bfs import bfs_search
from app.modules.search.ucs import ucs_search
from app.modules.search.astar import astar_search
from app.modules.search.service import SearchService

__all__ = [
    "CampusGraph",
    "ScaledEuclideanHeuristic",
    "bfs_search",
    "ucs_search",
    "astar_search",
    "SearchService",
]

