# Python release dates are kept in the code

Classifiers for a Python version are published long before that version is released, so the official list cannot tell us whether a version is out. We keep a table of release dates in the code instead of requesting them, so that `troml` works offline and is fast enough for `pre-commit`.

## Consequences

- The table needs a new line about once a year. Until then, newer versions are treated as unreleased, because suggesting a version too late is better than claiming support for one that nobody can test.
- `troml check` can start to fail on the day a new Python version is released, without a change to the package. This is on purpose.
