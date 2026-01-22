import json
from typing import Optional

import typer
from rich.console import Console
from rich.table import Table

from worldwise_cli.config import get_session
from worldwise_core.services.country_repository import CountryRepository
from worldwise_core.models.country import Country, GovernmentType, Alliance


console = Console()


def format_population(pop: int) -> str:
    """Format population with abbreviations."""
    if pop >= 1_000_000_000:
        return f"{pop / 1_000_000_000:.1f}B"
    elif pop >= 1_000_000:
        return f"{pop / 1_000_000:.1f}M"
    elif pop >= 1_000:
        return f"{pop / 1_000:.1f}K"
    return str(pop)


def display_countries_table(countries: list[Country]) -> None:
    """Display countries in a rich table."""
    table = Table(title=f"Countries ({len(countries)} results)")
    table.add_column("ISO", style="cyan", width=4)
    table.add_column("Name", style="white", width=25)
    table.add_column("Capital", style="yellow", width=18)
    table.add_column("Region", style="green", width=15)
    table.add_column("Population", style="magenta", justify="right", width=10)
    table.add_column("Government", style="blue", width=18)

    for country in countries:
        gov_type = country.government_type.value.replace("_", " ").title()
        table.add_row(
            country.iso_code,
            f"{country.flag_emoji or ''} {country.name}",
            country.capital,
            country.region,
            format_population(country.population),
            gov_type,
        )

    console.print(table)


def list_countries(
    region: Optional[str] = typer.Option(
        None,
        "--region",
        "-r",
        help="Filter by region (e.g., Europe, Asia)",
    ),
    nato: bool = typer.Option(
        False,
        "--nato",
        help="Show only NATO member countries",
    ),
    eu: bool = typer.Option(
        False,
        "--eu",
        help="Show only EU member countries",
    ),
    government: Optional[str] = typer.Option(
        None,
        "--government",
        "-g",
        help="Filter by government type (e.g., democracy, monarchy)",
    ),
    json_output: bool = typer.Option(
        False,
        "--json",
        "-j",
        help="Output in JSON format",
    ),
) -> None:
    """
    List all countries with optional filters.

    Examples:
        worldwise list --region Europe
        worldwise list --nato
        worldwise list --eu
        worldwise list --government democracy
    """
    with get_session() as session:
        repo = CountryRepository(session)

        # Apply filters
        if nato:
            countries = repo.get_nato_members()
        elif eu:
            countries = repo.get_eu_members()
        elif region:
            countries = repo.filter_by_region(region)
        elif government:
            try:
                gov_type = GovernmentType(government.lower())
                countries = repo.filter_by_government_type(gov_type)
            except ValueError:
                valid_types = [g.value for g in GovernmentType]
                console.print(f"[red]Invalid government type: {government}[/red]")
                console.print(f"[yellow]Valid types: {', '.join(valid_types)}[/yellow]")
                raise typer.Exit(code=1)
        else:
            countries = repo.get_all()

        if not countries:
            console.print("[yellow]No countries found matching the criteria.[/yellow]")
            raise typer.Exit(code=0)

        if json_output:
            output = [c.model_dump(mode="json") for c in countries]
            console.print_json(json.dumps(output))
        else:
            display_countries_table(countries)
