import typer

from troml.commands.check import check
from troml.commands.suggest import suggest

app = typer.Typer(no_args_is_help=True)

app.command()(check)
app.command()(suggest)
