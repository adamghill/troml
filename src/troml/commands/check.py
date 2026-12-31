from pathlib import Path
from typing import Annotated

import typer
from typeguard import typechecked

from troml.linter import lint
from troml.loader import get_path


@typechecked
def check(
    path: Annotated[Path, typer.Argument(help="The path of the pyproject.toml.")] = Path("."),
) -> None:
    """Check if there are missing, outdated, or invalid classifiers for a library."""

    result = lint(get_path(path))

    if result.has_suggestions:
        typer.secho("\nThere are suggested classifiers", err=True, fg=typer.colors.RED)

    if result.outdated:
        typer.secho("\nThere are outdated classifiers", err=True, fg=typer.colors.RED)

    if result.invalid:
        typer.secho("\nThere are invalid classifiers", err=True, fg=typer.colors.RED)

    if not result.is_ok:
        raise typer.Exit(1)

    typer.secho("\nNo suggested classifiers ✨", fg=typer.colors.GREEN)
