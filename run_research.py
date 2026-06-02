"""
CLI Runner: Command-line interface for running research without the UI.
Useful for testing, automation, and CI pipelines.

Usage:
    python run_research.py "What is the future of quantum computing?"
    python run_research.py "Climate change impact on agriculture" --depth 3 --no-pdf
"""
import asyncio
import argparse
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from app.workflows.orchestrator import run_research

console = Console()


async def main(query: str, depth: int, export_pdf: bool):
    console.print(Panel.fit(
        f"[bold violet]🔬 AI Research Assistant[/bold violet]\n"
        f"[dim]Query:[/dim] [yellow]{query}[/yellow]\n"
        f"[dim]Depth:[/dim] {depth} | [dim]PDF Export:[/dim] {export_pdf}",
        border_style="violet",
    ))

    async def log_callback(msg: str):
        # Color-code log messages
        if "✅" in msg:
            console.print(f"  [green]{msg}[/green]")
        elif "⚠️" in msg or "❌" in msg:
            console.print(f"  [yellow]{msg}[/yellow]")
        elif "📊" in msg or "⚖️" in msg:
            console.print(f"  [cyan]{msg}[/cyan]")
        else:
            console.print(f"  [dim]{msg}[/dim]")

    try:
        result = await run_research(
            query=query,
            max_depth=depth,
            export_pdf=export_pdf,
            log_callback=log_callback,
        )

        report = result["report"]
        console.print()
        console.print(Panel(
            Markdown(report.markdown_report[:3000] + "\n\n*[truncated — see full report in exports/]*"),
            title=f"[bold]📄 {report.title}[/bold]",
            border_style="green",
        ))

        console.print(f"\n[green]✅ Research complete![/green]")
        console.print(f"  [dim]Trace ID:[/dim]    {result['trace_id']}")
        if result.get("markdown_path"):
            console.print(f"  [dim]Markdown:[/dim]    {result['markdown_path']}")
        if result.get("pdf_path"):
            console.print(f"  [dim]PDF:[/dim]         {result['pdf_path']}")

    except Exception as e:
        console.print(f"[red]❌ Research failed: {e}[/red]")
        sys.exit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Multi-Agent AI Research Assistant CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("query", help="The research question to investigate.")
    parser.add_argument("--depth", type=int, default=2, choices=range(1, 6),
                        help="Research depth (1-5). Default: 2")
    parser.add_argument("--no-pdf", action="store_true",
                        help="Skip PDF export.")

    args = parser.parse_args()
    asyncio.run(main(args.query, args.depth, not args.no_pdf))
