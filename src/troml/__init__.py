import typer

from troml.commands.check import check
from troml.commands.suggest import suggest

app = typer.Typer()


@app.callback(invoke_without_command=True)
def main(ctx: typer.Context) -> None:
    """Suggests classifiers for a Python package."""

    if ctx.invoked_subcommand is None:
        ctx.invoke(suggest)


app.command()(check)
app.command()(suggest)
