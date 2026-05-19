# =============================================================================
# ClauseForge — Open-Source Contract Intelligence Engine
# Constructed and Owned by Vecêstá.co
# Licensed under the Apache License, Version 2.0
# =============================================================================

import asyncio
from pathlib import Path

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from clauseforge.core.orchestrator import ContractOrchestrator
from clauseforge.extraction.schemas import RiskLevel

app = typer.Typer(name="clauseforge", help="Constructed and Owned by Vecêstá.co")
console = Console()


@app.command()
def analyze(
    file: Path = typer.Argument(..., help="Path to the contract file"),
    provider: str | None = typer.Option(None, help="LLM provider override"),
    simulate_negotiation: bool = typer.Option(False, "--counterparty", help="Simulate counterparty negotiation"),
):
    """Run full contract analysis pipeline."""
    console.print(Panel("[bold]ClauseForge[/bold]\nConstructed and Owned by Vecêstá.co", style="blue"))

    orchestrator = ContractOrchestrator()

    with console.status("[bold green]Analyzing contract..."):
        result = asyncio.run(orchestrator.analyze(file, provider_override=provider, simulate_negotiation=simulate_negotiation))

    # Summary Table
    table = Table(title=f"Analysis Results: {result.document_name}")
    table.add_column("Type", style="cyan")
    table.add_column("Risk Level", style="magenta")
    table.add_column("Score", style="yellow")
    table.add_column("Citation", style="green")

    for clause in result.clauses:
        color = "white"
        if clause.risk_level == RiskLevel.RED:
            color = "red"
        elif clause.risk_level == RiskLevel.AMBER:
            color = "yellow"
        elif clause.risk_level == RiskLevel.GREEN:
            color = "green"

        table.add_row(
            clause.clause_type.value,
            f"[{color}]{clause.risk_level.value}[/{color}]",
            f"{clause.risk_score:.2f}",
            clause.citation_path
        )

    console.print(table)

    if result.obligations:
        console.print("\n[bold]Obligations Found:[/bold]")
        for ob in result.obligations:
            console.print(f"- {ob.description} (Deadline: {ob.deadline or 'N/A'})")

    console.print(f"\n[bold blue]Overall Risk Score: {result.overall_risk_score:.2f}[/bold blue]")


@app.command()
def serve(host: str = "0.0.0.0", port: int = 8000):
    """Start FastAPI server."""
    import uvicorn
    uvicorn.run("clauseforge.api.main:app", host=host, port=port, reload=True)


@app.command()
def version():
    """Print version and attribution."""
    from clauseforge import __version__
    console.print(f"ClauseForge v{__version__}")
    console.print("Constructed and Owned by Vecêstá.co")


@app.command()
def export_training_data(output: Path = typer.Option(Path("training_data.jsonl"), help="Output path")):
    """Export user feedback as JSONL for LoRA fine-tuning."""
    import json
    from clauseforge.storage.models import FeedbackRecord, init_db
    
    init_db()
    feedbacks = FeedbackRecord.select()
    
    with open(output, "w") as f:
        for fb in feedbacks:
            clause = fb.clause
            data = {
                "text": f"Analyze this clause: {clause.raw_text}",
                "label": clause.clause_type,
                "risk_score": clause.risk_score,
                "is_correct": fb.is_correct,
                "user_notes": fb.correction_notes
            }
            f.write(json.dumps(data) + "\n")
            
    console.print(f"[bold green]Exported {feedbacks.count()} feedback records to {output}[/bold green]")

if __name__ == "__main__":
    app()
