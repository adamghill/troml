# troml

`troml` is a linter for the classifiers of a Python package. It compares them with what the rest of `pyproject.toml` says.

## Language

**Classifier**:
A string from the official list that describes a package on PyPI, e.g. `Framework :: Django :: 5.2`.
_Avoid_: Tag, trove, category

**Requirement**:
What a package says it works with, either its Python version or a dependency, along with the allowed versions.
_Avoid_: Constraint, framework

**Supported version**:
A major or major.minor version with at least one release that a requirement allows.
_Avoid_: Compatible version, tested version

**Suggested classifier**:
A classifier that a package does not have, but its requirements say it should.
_Avoid_: Missing classifier, recommended classifier

**Outdated classifier**:
A classifier for a version that is not supported by any requirement it matches.
_Avoid_: Stale classifier, old classifier, deprecated classifier

**Invalid classifier**:
A classifier that is not in the official list, usually because of a typo. An unknown version of a known classifier is not invalid, since it can be newer than the list.
_Avoid_: Unknown classifier, wrong classifier

**Legacy license classifier**:
A license classifier in a package that also declares its license in the standard field, which replaces it.
_Avoid_: Deprecated license
