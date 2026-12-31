import? '../django-lib-conventions/release.justfile'

# List commands
_default:
    just --list --unsorted --justfile {{ justfile() }}

# Set up .venv with the dev group and install the git hooks
sync:
    uv sync
    uvx prek install

# Unit tests
test *ARGS:
    .venv/bin/python -m pytest {{ ARGS }}

# The lines and branches the tests miss: test them, delete them, or leave them on purpose
coverage *ARGS:
    .venv/bin/python -m pytest --cov=troml {{ ARGS }}

# The tests on every supported Python version
matrix:
    for python in 3.11 3.12 3.13 3.14 3.15; do uv run --isolated --locked --python $python pytest || exit 1; done

# Lint Python
lint:
    .venv/bin/ruff check src tests
    .venv/bin/ruff format --check src tests

# Format Python
fmt:
    .venv/bin/ruff format src tests
    .venv/bin/ruff check --fix src tests

# Functions with a cyclomatic complexity over MAX: a reason to look, not to split. Never fails
complexity MAX="10":
    .venv/bin/ruff check --select C901 --config "lint.mccabe.max-complexity={{ MAX }}" --output-format concise --exit-zero src

# Type-check the package code with ty
type *ARGS="src":
    .venv/bin/ty check {{ ARGS }}

# Lint, type-check and test: run before you commit
check: lint type test

# Build the sdist and wheel into dist/
build:
    rm -rf dist && uv build
