from dataclasses import dataclass
from pathlib import Path

import typer
from packaging.requirements import Requirement
from trove_classifiers import classifiers as trove_classifiers
from typeguard import typechecked

from troml.release_dates import is_released
from troml.requirements import has_minimum_version, is_version_supported, match_classifier


@dataclass
class Classifier:
    """Base classifier."""

    classifiers: set

    @typechecked
    def handle(self, *args, **kwargs) -> None:
        raise NotImplementedError()


# Directories that can have a `py.typed` file which is not for the package itself
IGNORED_DIRECTORIES = {"build", "dist", "docs", "examples", "node_modules", "test", "tests", "vendor", "venv"}


@typechecked
def has_py_typed(path: Path) -> bool:
    """Whether there is a `py.typed` in the directory or in a package, e.g. `package/` or `src/package/`."""

    for pattern in ("py.typed", "*/py.typed", "*/*/py.typed"):
        for file in path.glob(pattern):
            directories = file.relative_to(path).parts[:-1]

            if not any(d.startswith(".") or d in IGNORED_DIRECTORIES for d in directories):
                return True

    return False


@dataclass
class TypingTypedClassifier(Classifier):
    """Typing :: Typed classifier."""

    @typechecked
    def handle(self, path: Path) -> None:
        typed_classifier = "Typing :: Typed"

        if typed_classifier not in self.classifiers and has_py_typed(path):
            typer.secho(" - Add typed classifier based on py.typed file", fg=typer.colors.GREEN)
            self.classifiers.add(typed_classifier)


@dataclass
class LicenseClassifier(Classifier):
    """Deal with the legacy license classifier."""

    @typechecked
    def handle(self, project: dict) -> None:
        # Only a license expression, e.g. `license = "MIT"`, replaces the classifiers. The older
        # `license = { text = "MIT" }` and `license-files` do not say which license it is in a standard way.
        if isinstance(project.get("license"), str):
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

        is_python = requirement.name.lower() == "python"
        matches = {c: match["version"] for c in trove_classifiers if (match := match_classifier(requirement, c))}
        has_minor_versions = any(version and "." in version for version in matches.values())

        for classifier, version in matches.items():
            if classifier in self.classifiers:
                continue

            if version:
                # Without a minimum version, every version ever released would be suggested
                if not has_minimum_version(requirement.specifier):
                    continue

                # Major versions, e.g. "Django :: 6", do not add anything to "Django :: 6.0"
                if "." not in version and has_minor_versions:
                    continue

                if not is_version_supported(requirement.specifier, version):
                    continue

                if not is_released(requirement.name, version):
                    continue
            elif is_python:
                # "Python" does not add anything to "Python :: 3.14"
                continue

            new_classifiers.add(classifier)

        self.classifiers.update(new_classifiers)

        if len(new_classifiers) > 1:
            typer.secho(f" - Add {len(new_classifiers)} classifiers for {requirement}", fg=typer.colors.GREEN)
        elif len(new_classifiers) == 1:
            typer.secho(f" - Add classifier for {requirement}", fg=typer.colors.GREEN)
