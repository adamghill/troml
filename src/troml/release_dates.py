from datetime import UTC, date, datetime

from packaging.version import Version
from typeguard import typechecked

# Classifiers for a version can be published months before that version is released. Add new versions here once the
# exact date is known:
# - Python: https://peps.python.org/api/release-cycle.json
# - Django: https://www.djangoproject.com/download/
RELEASE_DATES = {
    "python": {
        "3.14": date(2025, 10, 7),
        "3.15": date(2026, 10, 9),
        "3.16": date(2027, 10, 6),
    },
    "django": {
        "5.2": date(2025, 4, 2),
        "6.0": date(2025, 12, 3),
        "6.1": date(2026, 8, 5),
    },
}


@typechecked
def is_released(name: str, version: str, today: date | None = None) -> bool:
    """Whether a major.minor version is released.

    Versions newer than the known release dates are considered unreleased. If there are no known release dates for the
    name, every version is considered released.
    """

    release_dates = RELEASE_DATES.get(name.lower())

    if release_dates is None:
        return True

    today = today or datetime.now(tz=UTC).date()

    if release_date := release_dates.get(version):
        return release_date <= today

    return Version(version) < min(Version(v) for v in release_dates)
