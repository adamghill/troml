# troml 🥁

`troml` is a linter for the classifiers of a Python package. It finds classifiers that are missing, outdated, or invalid.

It supports modern Python packages that use the [`pyproject.toml`](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/) standard (aka [PEP 621](https://peps.python.org/pep-0621/) and [PEP 639](https://peps.python.org/pep-0639/)). `troml` also follows [PEP 561](https://peps.python.org/pep-0561/) to determine whether a package should be considered typed or not.

![Screenshot of troml in action](https://github.com/adamghill/troml/blob/main/troml.png?raw=true)

## Usage

### `uvx`

`uv` is an extremely fast Python package and project manager, written in Rust. `uvx` is an alias for [`uv tool run ...`](https://docs.astral.sh/uv/concepts/tools/).

1. Install [`uv`](https://docs.astral.sh/uv/getting-started/installation/)
2. Go to a directory with source code for a Python package
3. `uvx troml`

### `pipx`

`pipx` is a way to run install and run Python applications in isolated environments.

1. Install [`pipx`](https://pipx.pypa.io/latest/installation/)
2. `pipx install troml`
3. Go to a directory with source code for a Python package
4. `troml`

### `pip --user`

Install `troml` to the Python user install directory. More details [in the pip docs](https://pip.pypa.io/en/stable/cli/pip_install/#cmdoption-user).

1. `pip install --user troml`
2. Go to a directory with source code for a Python package
3. `troml`

## CLI arguments

### path

Each command optionally accepts a path as the first argument. Defaults to `.` for the current directory.

`uvx troml suggest /path/to/pyproject.toml`

### suggest

Provides an output of suggested classifiers. The default if no other command is used.

`uvx troml suggest /path/to/pyproject.toml`

#### --fix

Automatically add classifiers in the `pyproject.toml` based on the suggestions. Will not remove outdated or invalid classifiers.

`uvx troml suggest --fix /path/to/pyproject.toml`

#### --prune

Remove outdated classifiers. Only changes `pyproject.toml` if used with `--fix`.

`uvx troml suggest --fix --prune /path/to/pyproject.toml`

#### --no-multiline

Output the classifiers in a single-line. No-op if used without `--fix`.

`uvx troml suggest --fix --no-multiline /path/to/pyproject.toml`

### check

Exits with an error code if there are any suggested, outdated, or invalid classifiers. Useful for `pre-commit`, CI/CD, etc.

`uvx troml check /path/to/pyproject.toml`

## pre-commit

Add `troml` to `.pre-commit-config.yaml` to run `troml check` when the `pyproject.toml` in the root of the repository or a `py.typed` file changes.

```yaml
repos:
  - repo: https://github.com/adamghill/troml
    rev: 0.6.1
    hooks:
      - id: troml
```

## Supported classifiers

### Python version

`troml` will read `project.python-requires` and suggest classifiers based on it. Python versions that have not been released yet are not suggested.

### License (deprecated)

`troml` will suggest removing the legacy license classifiers if `project.license` is a license expression, e.g. `license = "MIT"`. The older `license = { text = "MIT" }` does not replace them.

### Dependencies

`troml` will suggest classifiers based on the dependencies in `project.dependencies`, `project.dependency-groups`, and `tool.uv.constraint-dependencies`.

Versions are only suggested if the dependency has a minimum version, e.g. `django>=5.2`. Django versions that have not been released yet are not suggested.

### Typing

`troml` will suggest the "Typing :: Typed" classifier based on the existence of a `py.typed` file in the package, e.g. `package/py.typed` or `src/package/py.typed`, or in the same directory as the `pyproject.toml` file.

## Problems with existing classifiers

### Outdated

Versions that are not supported by `project.requires-python` or a dependency, e.g. `Programming Language :: Python :: 3.8` with `requires-python = ">=3.13"`.

### Invalid

Classifiers that do not exist, usually because of a typo. PyPI rejects packages with invalid classifiers. Unknown versions, e.g. `Framework :: Django :: 99.0`, are not reported because they can be newer than the installed list of classifiers. `Private :: Do Not Upload` and other `Private` classifiers are allowed.

## FAQ

### Does this add classifiers interactively?

Nope and it's not something I would add in. Take a look at https://codeberg.org/kfdm/add-classifiers or https://github.com/jvllmr/trove-setup if that's what you are looking for.

## What's with the name?

- The classifiers for Python are called ["Trove classifiers"](https://pypi.org/classifiers/)
- Modern Python packages use TOML for configuration

"trove" 🤝 "TOML"

In a happy coincidence, "trommel" in Dutch means "drum".

## Development

1. Install [uv](https://docs.astral.sh/uv/) and [just](https://just.systems/man/en/packages.html)
2. `just sync`

### Run from source

`uv run troml suggest [PATH-TO-PYPROJECT-TOML]`

### Commands

- unit tests (via `pytest`): `just test`
- unit tests on every supported Python version: `just matrix`
- linting (via `ruff`): `just lint`
- type checking (via `ty`): `just type`
- unit test coverage (via `coverage.py`): `just coverage`
- lint, type check, and test: `just check`

## Inspiration

- https://indieweb.social/@adamghill/115174743670090084
- another approach from @kfdm: https://codeberg.org/kfdm/add-classifiers
- post about `add-classifers`: https://paultraylor.net/blog/2025/add-classifiers/
- https://github.com/jvllmr/trove-setup
- https://pypi.org/project/typer/ for creating the CLI

## License

[MIT](LICENSE)
