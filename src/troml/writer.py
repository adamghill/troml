from pathlib import Path

from tomlkit import dumps, parse
from tomlkit.items import Array, Trivia
from typeguard import typechecked


@typechecked
def write(pyproject_path: Path, classifiers: list[str], multiline: bool = True) -> None:
    doc = parse(pyproject_path.read_text())

    if "project" not in doc:
        raise AssertionError("Missing `project` table")

    array = Array([], trivia=Trivia(), multiline=multiline)

    for classifier in sorted(classifiers):
        if multiline:
            array.add_line(classifier)
        else:
            array.append(classifier)

    doc["project"]["classifiers"] = array  # ty: ignore[invalid-assignment] - `project` is always a table

    pyproject_path.write_text(dumps(doc))
