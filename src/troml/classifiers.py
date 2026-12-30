import re
from copy import copy
from dataclasses import dataclass
from pathlib import Path

import typer
from packaging.requirements import Requirement
from packaging.version import parse as version_parse
from trove_classifiers import classifiers as trove_classifiers
from typeguard import typechecked

from troml.loader import get_pyproject_data
from troml.python_versions import is_python_released


@typechecked
def get_suggested_classifiers(path: Path) -> tuple[list[str], list[str]]:
    """Get suggested classifiers for a library."""

    data = get_pyproject_data(path)

    project = data.get("project", {})
    classifiers = project.get("classifiers", [])

    suggested_classifiers = set(copy(classifiers))

    TypingTypedClassifier(suggested_classifiers).handle(path=path)
    LicenseClassifier(suggested_classifiers).handle(project=project)
    PythonClassifier(suggested_classifiers).handle(project=project)
    DependenciesClassifier(suggested_classifiers).handle(data=data)

    sorted_suggested_classifiers = sorted(suggested_classifiers)

    return (classifiers, sorted_suggested_classifiers)


@dataclass
class Classifier:
    """Base classifier."""

    classifiers: set

    @typechecked
    def handle(self, *args, **kwargs) -> None:
        raise NotImplementedError()


@dataclass
class TypingTypedClassifier(Classifier):
    """Typing :: Typed classifier."""

    @typechecked
    def handle(self, path: Path) -> None:
        typed_classifier = "Typing :: Typed"

        if (path / "py.typed").exists() and typed_classifier not in self.classifiers:
            typer.secho(" - Add typed classifier based on py.typed file", fg=typer.colors.GREEN)
            self.classifiers.add(typed_classifier)


@dataclass
class LicenseClassifier(Classifier):
    """Deal with the legacy license classifier."""

    @typechecked
    def handle(self, project: dict) -> None:
        if project.get("license") or project.get("license-files"):
            for classifier in list(self.classifiers):
                if classifier.startswith("License :: "):
                    typer.secho(
                        " - Remove legacy license classifier (https://peps.python.org/pep-0639/#deprecate-license-classifiers)",
                        fg=typer.colors.RED,
                    )
                    self.classifiers.remove(classifier)


@dataclass
class PythonClassifier(Classifier):
    """Python classifiers."""

    @typechecked
    def handle(self, project: dict) -> None:
        if requires_python := project.get("requires-python"):
            dependency = f"Python{requires_python}"
            DependencyClassifier(self.classifiers).handle(dependency)


@dataclass
class DependenciesClassifier(Classifier):
    """Dependencies classifiers."""

    @typechecked
    def handle(self, data: dict) -> None:
        for dependency in self.get_dependencies(data=data):
            DependencyClassifier(self.classifiers).handle(dependency)

    @typechecked
    def get_dependencies(self, data: dict) -> list[str]:
        project = data.get("project", {})
        tool = data.get("tool", {})

        dependencies = []

        if project_dependencies := project.get("dependencies", []):
            for dependency in project_dependencies:
                dependencies.append(dependency)

        for _, group_dependencies in project.get("dependency-groups", {}).items():
            for dependency in group_dependencies:
                # `dependency`` can be a `dict` with a "include-group" key, however those will already be added to the
                # list of dependencies
                if isinstance(dependency, str):
                    dependencies.append(dependency)

        if constraint_dependencies := tool.get("uv", {}).get("constraint-dependencies", []):
            for dependency in constraint_dependencies:
                dependencies.append(dependency)

        # TODO: Handle non-standard tools here, e.g. poetry, etc

        return dependencies


@dataclass
class DependencyClassifier(Classifier):
    """Dependency classifiers"""

    @typechecked
    def handle(self, dependency: str) -> None:
        requirement = Requirement(dependency)
        specifier_versions = self.get_specifier_versions(requirement=requirement)

        requirement_name = requirement.name.replace("-", " ").replace("_", " ")

        dependency_pattern = rf"^(Framework|Programming Language) :: {requirement_name}( :: (?P<version>\d+(\.\d+)?))?$"
        new_classifiers: set = set()

        for classifier in trove_classifiers:
            if match := re.match(dependency_pattern, classifier, re.IGNORECASE):
                potential_classifier = match.string
                version = match.groupdict().get("version")

                if version and not requirement.specifier.contains(version) and version not in specifier_versions:
                    continue

                if version and requirement.name.lower() == "python" and not is_python_released(version):
                    continue

                if potential_classifier and potential_classifier not in (self.classifiers | new_classifiers):
                    new_classifiers.add(potential_classifier)

        self.classifiers.update(new_classifiers)

        if len(new_classifiers) > 1:
            typer.secho(f" - Add {len(new_classifiers)} classifiers for {requirement}", fg=typer.colors.GREEN)
        elif len(new_classifiers) == 1:
            typer.secho(f" - Add classifier for {requirement}", fg=typer.colors.GREEN)

    @typechecked
    def get_specifier_versions(self, requirement: Requirement) -> set[str]:
        """Get the major.minor versions in requirement specifier for potential inclusion in classifiers.

        This ensures things similar to:
        - `Python>=3.9.7` requirement includes "Programming Language :: Python :: 3.9"
        - `Django>=5.1.1` requirement includes "Framework :: Django :: 5.1"

        Upper limits and exclusions are skipped because they do not mean the version is supported, e.g. `Python<3.14`.
        """

        specifier_versions = set()

        for specifier in requirement.specifier:
            if specifier.operator in ("<", "<=", "!="):
                continue

            version = version_parse(specifier.version.removesuffix(".*"))
            major_minor_version = f"{version.major}.{version.minor}"

            if major_minor_version not in specifier_versions:
                specifier_versions.add(major_minor_version)

        return specifier_versions
