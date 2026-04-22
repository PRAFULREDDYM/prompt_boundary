from typing import List, Dict, Optional
import time
from datetime import datetime
from prompt_boundary.scanner.models import RawPromptDef, RawLinkDef
from prompt_boundary.graph.models import PromptNode, PromptEdge, PromptGraph
from prompt_boundary.constants import (
    CONFIDENCE_MAP, EDGE_FEEDS_OUTPUT, EDGE_SHARES_VARIABLE, 
    EDGE_PROXIMITY, EDGE_SEQUENTIAL_CHAIN, PROXIMITY_THRESHOLD
)

class GraphBuilder:
    """
    Builds a PromptGraph from raw scanner outputs using dependency rules.
    """

    def __init__(self):
        self.nodes: Dict[str, PromptNode] = {}
        self.edges: List[PromptEdge] = []

    def build(self, prompts: List[RawPromptDef], links: List[RawLinkDef], root: str, scanned_files: List[str]) -> PromptGraph:
        # 1. Create all nodes first
        for p in prompts:
            node = PromptNode(
                id=p.node_id,
                name=p.name,
                file=p.file,
                line=p.line,
                framework=p.framework,
                template_text=p.template_text,
                variables=p.variables,
                metadata=p.metadata
            )
            self.nodes[node.id] = node

        # 2. Build explicit edges from scanner links
        self._build_explicit_edges(links)

        # 3. Apply heuristic rules
        self._apply_variable_flow_rules()
        self._apply_proximity_rules()

        # 4. Count frameworks
        framework_counts = {}
        for node in self.nodes.values():
            framework_counts[node.framework] = framework_counts.get(node.framework, 0) + 1

        return PromptGraph(
            nodes=self.nodes,
            edges=self.edges,
            scan_root=root,
            scanned_files=scanned_files,
            framework_counts=framework_counts,
            created_at=datetime.now().isoformat()
        )

    def _build_explicit_edges(self, links: List[RawLinkDef]):
        """
        Processes links explicitly found by framework extractors.
        """
        for link in links:
            source_id = self._resolve_node_id(link.source_name, link.file)
            target_id = self._resolve_node_id(link.target_name, link.file)

            if source_id and target_id:
                confidence = CONFIDENCE_MAP.get(link.link_type, 0.5)
                self.edges.append(PromptEdge(
                    source_id=source_id,
                    target_id=target_id,
                    edge_type=link.link_type,
                    confidence=confidence,
                    evidence=link.evidence or f"Explicit {link.link_type}",
                    file=link.file,
                    line=link.line
                ))

    def _apply_variable_flow_rules(self):
        """
        Rules 1 & 4: Output-variable-as-input and Shared variable name.
        """
        # Node A: outputs a variable (e.g., is named 'summary' or outputs to a chain named 'summary')
        # Node B: has {summary} in variables
        
        for tgt_id, target in self.nodes.items():
            for var in target.variables:
                # Find nodes that might provide this variable
                for src_id, source in self.nodes.items():
                    if src_id == tgt_id:
                        continue
                        
                    # Rule 1/4: Name matching
                    # If source name is same as target variable
                    if source.name == var:
                        # Higher confidence if in same file
                        confidence = 0.9 if source.file == target.file else 0.6
                        edge_type = EDGE_FEEDS_OUTPUT if confidence == 0.9 else EDGE_SHARES_VARIABLE
                        
                        self.edges.append(PromptEdge(
                            source_id=src_id,
                            target_id=tgt_id,
                            edge_type=edge_type,
                            confidence=confidence,
                            evidence=f"Variable '{var}' match",
                            file=target.file,
                            line=target.line
                        ))

    def _apply_proximity_rules(self):
        """
        Rule 3: Same-file proximity.
        """
        files = {n.file for n in self.nodes.values()}
        for file in files:
            nodes_in_file = sorted(
                [n for n in self.nodes.values() if n.file == file],
                key=lambda x: x.line
            )
            
            for i in range(len(nodes_in_file) - 1):
                n1 = nodes_in_file[i]
                n2 = nodes_in_file[i+1]
                
                if n2.line - n1.line <= PROXIMITY_THRESHOLD:
                    # Only add if no edge already exists between them
                    if not any(e.source_id == n1.id and e.target_id == n2.id for e in self.edges):
                        self.edges.append(PromptEdge(
                            source_id=n1.id,
                            target_id=n2.id,
                            edge_type=EDGE_PROXIMITY,
                            confidence=CONFIDENCE_MAP[EDGE_PROXIMITY],
                            evidence=f"Proximity: {n2.line - n1.line} lines",
                            file=file,
                            line=n2.line
                        ))

    def _resolve_node_id(self, name: str, file_hint: str) -> Optional[str]:
        """
        Tries to find a node ID for a given variable name.
        Prefers nodes in the same file.
        """
        # 1. Exact match with ID (if passed a full ID)
        if name in self.nodes:
            return name
            
        # 2. Match name in same file
        for node_id, node in self.nodes.items():
            if node.name == name and node.file == file_hint:
                return node_id
        
        # 3. Match name in any file (first one found)
        for node_id, node in self.nodes.items():
            if node.name == name:
                return node_id
                
        return None
