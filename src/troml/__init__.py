import typer

from troml.commands.check import app as check_app
from troml.commands.suggest import app as suggest_app

app = typer.Typer(no_args_is_help=True)

app.add_typer(check_app)
app.add_typer(suggest_app)
