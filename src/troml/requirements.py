import re

from packaging.requirements import Requirement
from packaging.specifiers import SpecifierSet
from packaging.version import InvalidVersion, Version
from typeguard import typechecked


@typechecked
def match_classifier(requirement: Requirement, classifier: str) -> re.Match | None:
    """Match a classifier for a requirement. The `version` group is `None` if the classifier does not have a version."""

    name = re.escape(requirement.name.replace("-", " ").replace("_", " "))

    return re.match(
        rf"^(Framework|Programming Language) :: {name}( :: (?P<version>\d+(\.\d+)?))?$",
        classifier,
        re.IGNORECASE,
    )


@typechecked
def has_minimum_version(specifier: SpecifierSet) -> bool:
    """Whether the specifier limits how old a version can be, e.g. `>=4.2`, but not `<6` or no specifier at all."""

    return any(s.operator not in ("<", "<=", "!=") for s in specifier)


@typechecked
def is_version_supported(specifier: SpecifierSet, version: str) -> bool:
    """Whether any release of a major or major.minor version is allowed by the specifier.

    Examples:
        - 3.9 is supported by `>=3.9.7` because of 3.9.7
        - 3.14 is not supported by `<3.14`
        - 5 is supported by `>=5.1`
    """

    if "." not in version:
        return any(is_version_supported(specifier, f"{version}.{minor}") for minor in range(100))

    major, minor = (int(part) for part in version.split("."))

    # Whether a release is allowed can only change next to a version in the specifier, so only those need to be checked
    # along with the first and last possible releases.
    releases = {Version(f"{version}.0"), Version(f"{version}.9999")}

    for s in specifier:
        try:
            limit = Version(s.version.removesuffix(".*"))
        except InvalidVersion:
            continue

        if (limit.major, limit.minor) == (major, minor):
            releases.add(limit)
            releases.add(Version(f"{version}.{limit.micro + 1}"))
            releases.add(Version(f"{version}.{max(limit.micro - 1, 0)}"))

    return any(specifier.contains(release, prereleases=True) for release in releases)
