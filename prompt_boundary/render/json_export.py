import json
from prompt_boundary.graph.models import PromptGraph

class JSONExporter:
    @classmethod
    def export(cls, graph: PromptGraph, output_path: str):
        data = {
            "nodes": [
                {
                    "id": n.id,
                    "name": n.name,
                    "file": n.file,
                    "line": n.line,
                    "framework": n.framework,
                    "template_text": n.template_text,
                    "variables": n.variables,
                    "is_dead_code": n.is_dead_code,
                    "is_load_bearing": n.is_load_bearing,
                    "has_implicit_branch": n.has_implicit_branch
                } for n in graph.nodes.values()
            ],
            "edges": [
                {
                    "source": e.source_id,
                    "target": e.target_id,
                    "type": e.edge_type,
                    "confidence": e.confidence,
                    "evidence": e.evidence
                } for e in graph.edges
            ],
            "metadata": {
                "scan_root": graph.scan_root,
                "frameworks": graph.framework_counts,
                "created_at": graph.created_at
            }
        }
        with open(output_path, "w") as f:
            json.dump(data, f, indent=2)
