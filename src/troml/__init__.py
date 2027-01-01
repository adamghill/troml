from typing import no_type_check

import typer

from troml.commands.check import check
from troml.commands.suggest import suggest

app = typer.Typer()


# Typer passes click's `Context` to a `typer.Context`, which typeguard would reject in the tests
@app.callback(invoke_without_command=True)
@no_type_check
def main(ctx: typer.Context) -> None:
    """Suggests classifiers for a Python package."""

    if ctx.invoked_subcommand is None:
        ctx.invoke(suggest)


app.command()(check)
app.command()(suggest)
