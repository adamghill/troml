# Changelog

## Unreleased

- Remove the `typeguard` dependency. Types are now only checked while troml's own tests run.

## 0.6.1

- Fix license classifiers being removed when `project.license` is not a license expression, e.g. `license = { text = "MIT" }`.

## 0.6.0

- `check` and `suggest` report outdated classifiers, e.g. Python 3.8 with `requires-python = ">=3.13"`. This can make `check` fail for packages that passed before.
- `check` and `suggest` report invalid classifiers.
- Add `--prune` option to `suggest --fix` to remove outdated classifiers.
- Find `py.typed` inside of the package, not only next to `pyproject.toml`.
- Don't suggest `Programming Language :: Python` or major versions, e.g. `Framework :: Django :: 6`, when there are more specific classifiers.
- Don't suggest versions of a dependency without a minimum version.
- Don't suggest unreleased Django versions.

## 0.5.0

- Add `pre-commit` hook.
- Fix unreleased Python versions being suggested.
- Fix versions excluded by an upper limit being suggested, e.g. 3.14 for `<3.14`.
- Fix error for wildcard versions, e.g. `!=3.12.*`.
- Fix `check` and `suggest` to accept the path of a `pyproject.toml` file, not only its directory.
- Check argument types at runtime with `typeguard`.
- Fix incorrect examples in the readme.

## 0.4.1

- Fix to only show typed output when that classified is added.

## 0.4.0

- Add `check` command.
- Add `--fix` option to `suggest` command.
- Add `--multiline` extra option for `--fix`.

## 0.3.0

- Much more generic handling of dependency classifiers, so Flask, Django CMS, FastAPI, etc. now work as expected.

## 0.2.0

- Improve output.

## 0.1.1

- Fix missing `packaging` requirement.

## 0.1.0

- Python classifiers based on `project.python-requires`
- Framework classifiers based on dependencies defined in `project.dependencies`, `project.dependency-groups`, `tool.uv.constraint-dependencies` (only supports Django for now)
- Typed classifer for an existing `py.typed` file
