"""
Campus navigation graph data structures and JSON loader.
Maintains coordinates and adjacency lists for 13 campus ground-truth nodes (design.md §6.6).
"""

from pathlib import Path
import json
from typing import Dict, List, Tuple
from app.core.exceptions import LocationNotFound, CampusAIError


class CampusGraph:
    """
    Undirected campus graph with coordinates and weighted edges.
    """

    def __init__(self) -> None:
        """
        Purpose : Initialize an empty campus graph structure.
        Inputs  : None.
        Returns : None.
        Raises  : None.
        """
        self.nodes: Dict[str, Tuple[float, float]] = {}
        self.adj: Dict[str, List[Tuple[str, float]]] = {}

    @classmethod
    def from_json(cls, json_path: Path | str) -> "CampusGraph":
        """
        Purpose : Load campus nodes, coordinates, and edges from JSON configuration file.
        Inputs  : json_path (Path | str): Path to campus_graph.json file.
        Returns : CampusGraph: Initialized graph instance.
        Raises  : FileNotFoundError if file is missing; CampusAIError if format is invalid.
        """
        path = Path(json_path)
        if not path.exists():
            raise FileNotFoundError(f"Campus graph JSON not found at {path}")

        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)

        graph = cls()
        # Load node coordinates
        for node_id, coords in data.get("nodes", {}).items():
            graph.nodes[node_id] = (float(coords[0]), float(coords[1]))
            graph.adj[node_id] = []

        # Load undirected edges
        for edge in data.get("edges", []):
            u = edge["from"]
            v = edge["to"]
            w = float(edge["weight"])

            if u not in graph.nodes or v not in graph.nodes:
                raise CampusAIError(f"Edge references unknown node: {u} <-> {v}")

            graph.adj[u].append((v, w))
            graph.adj[v].append((u, w))

        return graph

    def neighbors(self, node_id: str) -> List[Tuple[str, float]]:
        """
        Purpose : Retrieve adjacent neighbors and edge weights for a node.
        Inputs  : node_id (str): The node identifier.
        Returns : list of tuples: (neighbor_id, weight).
        Raises  : LocationNotFound if node_id is not in graph.
        """
        if node_id not in self.nodes:
            raise LocationNotFound(f"Node '{node_id}' does not exist in campus graph")
        return self.adj.get(node_id, [])

    def coordinates(self, node_id: str) -> Tuple[float, float]:
        """
        Purpose : Retrieve (x, y) coordinates for a node.
        Inputs  : node_id (str): Node identifier.
        Returns : tuple (float, float): (x, y) coordinate pair.
        Raises  : LocationNotFound if node_id is not in graph.
        """
        if node_id not in self.nodes:
            raise LocationNotFound(f"Node '{node_id}' does not exist in campus graph")
        return self.nodes[node_id]

