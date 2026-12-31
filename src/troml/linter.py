import re
from dataclasses import dataclass
from difflib import get_close_matches
from pathlib import Path

import typer
from packaging.requirements import Requirement
from trove_classifiers import all_classifiers
from typeguard import typechecked

from troml.classifiers import (
    DependenciesClassifier,
    LicenseClassifier,
    PythonClassifier,
    TypingTypedClassifier,
)
from troml.loader import get_pyproject_data
from troml.requirements import is_version_supported, match_classifier


@dataclass
class LintResult:
    """The classifiers of a library and what is wrong with them."""

    classifiers: list[str]
    suggested: list[str]
    outdated: list[str]
    invalid: list[str]

    @property
    def has_suggestions(self) -> bool:
        return sorted(self.classifiers) != self.suggested

    @property
    def is_ok(self) -> bool:
        return not (self.has_suggestions or self.outdated or self.invalid)


@typechecked
def lint(path: Path) -> LintResult:
    """Lint the classifiers of a library."""

    data = get_pyproject_data(path)
    project = data.get("project", {})
    classifiers = [str(classifier) for classifier in project.get("classifiers", [])]

    suggested = set(classifiers)

    TypingTypedClassifier(suggested).handle(path=path)
    LicenseClassifier(suggested).handle(project=project)
    PythonClassifier(suggested).handle(project=project)
    DependenciesClassifier(suggested).handle(data=data)

    return LintResult(
        classifiers=classifiers,
        suggested=sorted(suggested),
        outdated=get_outdated_classifiers(classifiers, data),
        invalid=get_invalid_classifiers(classifiers),
    )


@typechecked
def get_outdated_classifiers(classifiers: list[str], data: dict) -> list[str]:
    """Get classifiers for versions that none of the matching requirements support."""

    requirements = [
        Requirement(dependency)
        for dependency in DependenciesClassifier(set()).get_dependencies(data)
    ]

    if requires_python := data.get("project", {}).get("requires-python"):
        requirements.append(Requirement(f"Python{requires_python}"))

    outdated = []

    for classifier in classifiers:
        # A dependency can be listed more than once, e.g. with different markers
        matches = [
            (r, match["version"])
            for r in requirements
            if (match := match_classifier(r, classifier))
        ]
        versioned = [(r, version) for r, version in matches if version]

        if versioned and not any(
            is_version_supported(r.specifier, version) for r, version in versioned
        ):
            allowed = " or ".join(dict.fromkeys(str(r) for r, _ in versioned))
            typer.secho(
                f" - Outdated classifier: {classifier} (not supported by {allowed})",
                fg=typer.colors.RED,
            )
            outdated.append(classifier)

    return outdated


VERSION_PATTERN = re.compile(r" :: \d+(\.\d+)*$")
VERSIONED_CLASSIFIERS = {
    VERSION_PATTERN.sub("", c) for c in all_classifiers if VERSION_PATTERN.search(c)
}


@typechecked
def is_unknown_version(classifier: str) -> bool:
    """Whether only the version of a classifier is unknown, e.g. "Framework :: Django :: 99.0".

    It is probably newer than the installed list of classifiers, so it cannot be called invalid.
    """

    return (
        bool(VERSION_PATTERN.search(classifier))
        and VERSION_PATTERN.sub("", classifier) in VERSIONED_CLASSIFIERS
    )


@typechecked
def get_invalid_classifiers(classifiers: list[str]) -> list[str]:
    """Get classifiers that do not exist."""

    invalid = []

    for classifier in classifiers:
        # PyPI rejects every "Private" classifier, so they are used on purpose to prevent an upload
        if classifier in all_classifiers or classifier.startswith("Private ::"):
            continue

        if is_unknown_version(classifier):
            continue

        message = f" - Invalid classifier: {classifier}"

        if close_matches := get_close_matches(classifier, all_classifiers, n=1, cutoff=0.8):
            message = f"{message} (did you mean {close_matches[0]}?)"

        typer.secho(message, fg=typer.colors.RED)
        invalid.append(classifier)

    return invalid
