# troml is a linter for classifiers

`troml` answers one question: are the classifiers of this package correct? It only reports what can be shown from the package itself, so it does not guess at classifiers that are a judgment call, such as "Development Status" or "Topic". A linter that is sometimes wrong gets turned off.

## Considered Options

- **Generate a CI matrix from classifiers.** Prototyped as a `matrix` command. `requires-python` rarely has an upper limit, so it produced unsupported pairs such as Django 4.2 with Python 3.13, and it needed PyPI requests and a cache to replace a list that rarely changes.
