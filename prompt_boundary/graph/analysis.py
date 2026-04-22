import networkx as nx
from typing import List, Set, Dict, Any
from prompt_boundary.graph.models import PromptGraph, PromptNode
from prompt_boundary.scanner.template_parser import TemplateParser

class GraphAnalyzer:
    """
    Analyzes a PromptGraph for dead code, load-bearing prompts, and other metrics.
    """

    def __init__(self, graph: PromptGraph):
        self.graph = graph
        self.template_parser = TemplateParser()
        self.nx_graph = self._to_networkx()

    def analyze(self) -> PromptGraph:
        """
        Runs all analyses and updates node properties.
        Returns a new graph with updated nodes.
        """
        dead_nodes = self.find_dead_prompts()
        load_bearing_nodes = self.find_load_bearing_prompts()
        
        updated_nodes = {}
        for node_id, node in self.graph.nodes.items():
            # Check for implicit branch
            has_branch = self.template_parser.has_implicit_branch(node.template_text)
            
            updated_node = PromptNode(
                id=node.id,
                name=node.name,
                file=node.file,
                line=node.line,
                framework=node.framework,
                template_text=node.template_text,
                variables=node.variables,
                is_dead_code=node.id in dead_nodes,
                is_load_bearing=node.id in load_bearing_nodes,
                has_implicit_branch=has_branch,
                metadata=node.metadata
            )
            updated_nodes[node_id] = updated_node

        self.graph.nodes = updated_nodes
        return self.graph

    def find_dead_prompts(self) -> Set[str]:
        """
        Nodes with zero in-degree (no upstream dependencies).
        """
        dead = set()
        for node_id in self.graph.nodes:
            if self.nx_graph.in_degree(node_id) == 0:
                dead.add(node_id)
        return dead

    def find_load_bearing_prompts(self) -> Set[str]:
        """
        An articulation point in the undirected graph OR out-degree >= 3.
        """
        # Articulation points
        undirected = self.nx_graph.to_undirected()
        art_points = set(nx.articulation_points(undirected))
        
        # Out-degree >= 3
        high_out = {node_id for node_id in self.graph.nodes if self.nx_graph.out_degree(node_id) >= 3}
        
        return art_points.union(high_out)

    def find_longest_chain(self) -> List[str]:
        """
        Finds the longest path in the DAG (if it is a DAG).
        """
        if nx.is_directed_acyclic_graph(self.nx_graph):
            return nx.dag_longest_path(self.nx_graph)
        return []

    def summary(self) -> Dict[str, Any]:
        nodes = self.graph.nodes.values()
        return {
            "total_prompts": len(nodes),
            "dead_count": sum(1 for n in nodes if n.is_dead_code),
            "load_bearing_count": sum(1 for n in nodes if n.is_load_bearing),
            "branching_count": sum(1 for n in nodes if n.has_implicit_branch),
            "edge_count": len(self.graph.edges),
            "frameworks": self.graph.framework_counts
        }

    def _to_networkx(self) -> nx.DiGraph:
        dg = nx.DiGraph()
        dg.add_nodes_from(self.graph.nodes.keys())
        for edge in self.graph.edges:
            dg.add_edge(edge.source_id, edge.target_id, type=edge.edge_type, confidence=edge.confidence)
        return dg
