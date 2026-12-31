# Release dates are kept in the code

Classifiers for a version can be published months before that version is released: the one for Python 3.16 was available over a year early, and the one for Django 6.0 almost three months early. The official list cannot tell us whether a version is out, so we keep a table of release dates for Python and Django in the code. Requesting them instead would mean that `troml` does not work offline and is slower for `pre-commit`.

Other dependencies are not in the table, because every one of them adds upkeep. Their versions are suggested as soon as the classifier exists.

## Consequences

- The table needs a new line about once a year for Python and every eight months for Django. Until then, newer versions are treated as unreleased, because suggesting a version too late is better than claiming support for one that is not out.
- Only exact dates are added. A version that is announced for a month is left out until the day is known.
- `troml check` can start to fail on the day a new version is released, without a change to the package. This is on purpose.
- Pre-releases do not count as released, but a classifier that was added by hand for one is kept.
