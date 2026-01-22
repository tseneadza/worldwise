import json
from typing import Optional

import typer
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text

from worldwise_cli.config import get_session
from worldwise_core.services.country_repository import CountryRepository
from worldwise_core.models.country import Country


console = Console()


def format_population(pop: int) -> str:
    """Format population with commas."""
    return f"{pop:,}"


def format_area(area: float) -> str:
    """Format area with commas."""
    return f"{area:,.0f} km²"


def display_country_table(country: Country) -> None:
    """Display country data in a rich table."""
    table = Table(title=f"{country.flag_emoji or ''} {country.name}", show_header=False)
    table.add_column("Field", style="cyan", width=20)
    table.add_column("Value", style="white")

    table.add_row("Official Name", country.official_name)
    table.add_row("ISO Code", country.iso_code)
    table.add_row("Capital", country.capital)
    table.add_row("Region", f"{country.region} / {country.subregion}")
    table.add_row("Population", format_population(country.population))
    table.add_row("Area", format_area(country.area_km2))
    table.add_row("Government", country.government_type.value.replace("_", " ").title())
    table.add_row("Languages", ", ".join(country.languages))
    table.add_row("Currency", country.currency)
    table.add_row("Coordinates", f"{country.latitude:.4f}, {country.longitude:.4f}")

    if country.alliances:
        table.add_row("Alliances", ", ".join(a.value for a in country.alliances))

    if country.head_of_state:
        table.add_row("Head of State", country.head_of_state)

    if country.head_of_government:
        table.add_row("Head of Government", country.head_of_government)

    if country.bordering_countries:
        table.add_row("Borders", ", ".join(country.bordering_countries))

    console.print(table)


def display_facts_panel(country: Country) -> None:
    """Display interesting facts in a panel."""
    if not country.interesting_facts:
        return

    facts_text = Text()
    for i, fact in enumerate(country.interesting_facts, 1):
        facts_text.append(f"{i}. ", style="bold yellow")
        facts_text.append(f"{fact}\n", style="white")

    panel = Panel(
        facts_text,
        title="Interesting Facts",
        title_align="left",
        border_style="green",
    )
    console.print(panel)


def lookup(
    country: str = typer.Argument(
        ...,
        help="Country name or ISO code to look up",
    ),
    json_output: bool = typer.Option(
        False,
        "--json",
        "-j",
        help="Output in JSON format",
    ),
) -> None:
    """
    Look up information about a country.

    You can search by country name or ISO code (e.g., 'US', 'USA', 'United States').
    """
    with get_session() as session:
        repo = CountryRepository(session)

        # Try exact code match first
        result = repo.get_by_code(country)

        # If not found, search by name
        if not result:
            results = repo.search_by_name(country)
            if results:
                result = results[0]

        if not result:
            console.print(f"[red]Country not found: {country}[/red]")
            raise typer.Exit(code=1)

        if json_output:
            # Use model_dump with mode='json' for proper serialization
            output = result.model_dump(mode="json")
            console.print_json(json.dumps(output))
        else:
            display_country_table(result)
            display_facts_panel(result)
