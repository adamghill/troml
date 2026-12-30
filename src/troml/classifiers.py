from dataclasses import dataclass
from pathlib import Path

import typer
from packaging.requirements import Requirement
from trove_classifiers import classifiers as trove_classifiers
from typeguard import typechecked

from troml.python_versions import is_python_released
from troml.requirements import is_version_supported, match_classifier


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
        new_classifiers: set = set()

        for classifier in trove_classifiers:
            match = match_classifier(requirement, classifier)

            if match is None or classifier in self.classifiers:
                continue

            if version := match["version"]:
                # Only suggest a major version, e.g. "Python :: 3", if the first release of it is supported
                if "." not in version and not requirement.specifier.contains(version):
                    continue

                if not is_version_supported(requirement.specifier, version):
                    continue

                if requirement.name.lower() == "python" and not is_python_released(version):
                    continue

            new_classifiers.add(classifier)

        self.classifiers.update(new_classifiers)

        if len(new_classifiers) > 1:
            typer.secho(f" - Add {len(new_classifiers)} classifiers for {requirement}", fg=typer.colors.GREEN)
        elif len(new_classifiers) == 1:
            typer.secho(f" - Add classifier for {requirement}", fg=typer.colors.GREEN)
