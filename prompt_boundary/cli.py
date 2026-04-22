import click
import json
import os
from rich.console import Console
from rich.table import Table
from prompt_boundary.scanner.ast_walker import ASTWalker
from prompt_boundary.graph.builder import GraphBuilder
from prompt_boundary.graph.analysis import GraphAnalyzer

console = Console()

@click.group()
def cli():
    """prompt-boundary: map your LLM app's prompt dependency graph."""
    pass

@cli.command()
@click.argument("path", type=click.Path(exists=True))
@click.option("--output", "-o", help="Output file path (HTML, JSON, or DOT)")
@click.option("--format", "-f", type=click.Choice(["html", "json", "dot"]), default="html")
@click.option("--summary", is_flag=True, help="Show summary stats only")
def scan(path, output, format, summary):
    """Scan a codebase and generate a prompt dependency graph."""
    console.print(f"[bold blue]Scanning {path}...[/bold blue]")
    
    walker = ASTWalker(path)
    prompts, links = walker.scan()
    
    builder = GraphBuilder()
    graph = builder.build(prompts, links, path, walker.scanned_files)
    
    analyzer = GraphAnalyzer(graph)
    analyzed_graph = analyzer.analyze()
    stats = analyzer.summary()
    
    if summary:
        _print_summary(stats)
        return

    if not output:
        output = f"graph.{format}"

    if format == "json":
        from prompt_boundary.render.json_export import JSONExporter
        JSONExporter.export(analyzed_graph, output)
    elif format == "dot":
        from prompt_boundary.render.dot import DotExporter
        DotExporter.export(analyzed_graph, output)
    else:
        from prompt_boundary.render.html import HTMLExporter
        HTMLExporter.export(analyzed_graph, output)
    
    console.print(f"[bold green]Done! Report saved to {output}[/bold green]")

def _print_summary(stats):
    table = Table(title="Prompt-Boundary Scan Summary")
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="magenta")
    
    table.add_row("Total Prompts", str(stats["total_prompts"]))
    table.add_row("Dead Prompts", str(stats["dead_count"]))
    table.add_row("Load-Bearing", str(stats["load_bearing_count"]))
    table.add_row("Implicit Branching", str(stats["branching_count"]))
    table.add_row("Total Edges", str(stats["edge_count"]))
    
    console.print(table)
    
    if stats["frameworks"]:
        fw_table = Table(title="Frameworks Detected")
        fw_table.add_column("Framework", style="green")
        fw_table.add_column("Count", style="yellow")
        for fw, count in stats["frameworks"].items():
            fw_table.add_row(fw, str(count))
        console.print(fw_table)

def main():
    cli()

if __name__ == "__main__":
    main()
