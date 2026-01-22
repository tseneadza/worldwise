import typer

from worldwise_cli.commands.lookup import lookup
from worldwise_cli.commands.list_countries import list_countries
from worldwise_cli.commands.ask import ask

app = typer.Typer(
    name="worldwise",
    help="WorldWise - Learn about countries of the world",
    add_completion=False,
)

app.command("lookup")(lookup)
app.command("list")(list_countries)
app.command("ask")(ask)


@app.callback()
def main():
    """
    WorldWise CLI - Your guide to countries of the world.

    Use 'worldwise lookup <country>' to get country information.
    Use 'worldwise list' to see all countries.
    Use 'worldwise ask "<question>"' to ask the AI assistant.
    """
    pass


if __name__ == "__main__":
    app()
