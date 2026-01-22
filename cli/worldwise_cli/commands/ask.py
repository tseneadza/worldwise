from typing import Optional

import typer
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown

from worldwise_cli.config import get_session, get_api_key
from worldwise_core.services.country_repository import CountryRepository
from worldwise_core.services.ai_service import AIService


console = Console()


def ask(
    question: str = typer.Argument(
        ...,
        help="Question to ask the AI about countries",
    ),
    country: Optional[str] = typer.Option(
        None,
        "--country",
        "-c",
        help="Specific country context (name or ISO code)",
    ),
) -> None:
    """
    Ask the AI assistant a question about countries.

    Examples:
        worldwise ask "What are the largest countries in Europe?"
        worldwise ask "Tell me about the economy" --country France
        worldwise ask "Compare NATO and EU members"
    """
    try:
        api_key = get_api_key()
    except ValueError as e:
        console.print(f"[red]Error: {e}[/red]")
        console.print("[yellow]Please set ANTHROPIC_API_KEY environment variable.[/yellow]")
        raise typer.Exit(code=1)

    with get_session() as session:
        repo = CountryRepository(session)
        countries = []

        if country:
            # Try to find the specific country
            result = repo.get_by_code(country)
            if not result:
                results = repo.search_by_name(country)
                if results:
                    result = results[0]

            if result:
                countries = [result]
                console.print(f"[dim]Using context for: {result.name}[/dim]")
            else:
                console.print(f"[yellow]Country not found: {country}. Proceeding without country context.[/yellow]")

        # Call AI service
        console.print("[dim]Thinking...[/dim]")

        ai_service = AIService(api_key)
        response = ai_service.ask(question, countries if countries else None)

        # Display response
        md = Markdown(response.answer)
        panel = Panel(
            md,
            title="AI Response",
            title_align="left",
            border_style="blue",
            padding=(1, 2),
        )
        console.print(panel)

        # Display confidence and sources
        console.print(f"[dim]Confidence: {response.confidence:.0%} | Sources: {', '.join(response.sources)}[/dim]")
