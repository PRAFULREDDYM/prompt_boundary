from prompt_boundary.graph.models import PromptGraph

class DotExporter:
    @classmethod
    def export(cls, graph: PromptGraph, output_path: str):
        lines = ["digraph PromptGraph {"]
        lines.append('  node [shape=box, style=filled, fontname="Helvetica"];')
        
        for n in graph.nodes.values():
            color = "green"
            if n.is_load_bearing: color = "red"
            elif n.has_implicit_branch: color = "yellow"
            elif n.is_dead_code: color = "gray"
            
            lines.append(f'  "{n.id}" [label="{n.name}\\n({n.framework})", fillcolor="{color}"];')
            
        for e in graph.edges:
            style = "solid" if e.confidence >= 0.7 else "dashed"
            lines.append(f'  "{e.source_id}" -> "{e.target_id}" [label="{e.edge_type}", style="{style}"];')
            
        lines.append("}")
        with open(output_path, "w") as f:
            f.write("\n".join(lines))
