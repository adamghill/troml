# AGENTS.md

`troml` is a linter for the classifiers of a Python package. `GLOSSARY.md` defines the terms, such as "outdated" and "invalid".

## Conventions

Follows [django-lib-conventions](https://github.com/adamghill/django-lib-conventions) (`../django-lib-conventions/docs/conventions.md`).

```bash
just sync    # .venv and the git hooks
just check   # lint, type-check and test: run before you commit
just matrix  # the tests on every supported Python version
```

What's different here:

- It doesn't use Django, so the Django rules don't apply. The matrix is only Python versions.
- Tests are in `tests/` instead of in `tests/unit/`.
- There are no benchmarks.
- `project.license` is a license expression (`license = "MIT"`), without a license classifier.

## Decisions

Read the titles in `docs/adr/` before adding a check or a command, and read the records that apply.

## Release dates

`src/troml/release_dates.py` needs a new line when the exact release date of a Python or Django version is known. Without it, `troml` doesn't suggest that version.
