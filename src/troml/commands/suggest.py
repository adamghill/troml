from pathlib import Path
from typing import Annotated

import typer
from typeguard import typechecked

from troml.linter import lint
from troml.loader import get_path
from troml.utils import echo_classifiers
from troml.writer import write


@typechecked
def suggest(
    path: Annotated[Path, typer.Argument(help="The path of the pyproject.toml.")] = Path("."),
    fix: Annotated[bool, typer.Option(help="Automatically update classifiers.")] = False,  # noqa: FBT002
    multiline: Annotated[bool, typer.Option(help="Make classifiers multiline.")] = True,  # noqa: FBT002
    prune: Annotated[bool, typer.Option("--prune", help="Remove outdated classifiers.")] = False,  # noqa: FBT002
) -> None:
    """Suggest new classifiers for a library."""

    path = get_path(path)
    result = lint(path)
    suggested = result.suggested

    if prune:
        suggested = [classifier for classifier in suggested if classifier not in result.outdated]

    if sorted(result.classifiers) == suggested:
        typer.secho("\nNo classifier suggestions", fg=typer.colors.GREEN)
    else:
        # Print out current and suggested classifiers
        echo_classifiers("\nCurrent classifiers TOML", result.classifiers)
        echo_classifiers("\nSuggested classifiers TOML", suggested)

        if fix:
            pyproject_path = path / "pyproject.toml"
            typer.secho(f"\nWriting classifier suggestions to {pyproject_path}", fg=typer.colors.GREEN)
            write(pyproject_path=pyproject_path, classifiers=suggested, multiline=multiline)

    if result.outdated and not prune:
        typer.secho("\nUse `--fix --prune` to remove outdated classifiers", fg=typer.colors.YELLOW)

    if result.invalid:
        typer.secho("\nInvalid classifiers need to be fixed manually", fg=typer.colors.YELLOW)
