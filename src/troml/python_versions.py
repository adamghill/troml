from datetime import date, datetime, timezone

from packaging.version import Version
from typeguard import typechecked

# Classifiers for a Python version are published long before that version is released. Add new versions here once
# their release date is scheduled: https://peps.python.org/api/release-cycle.json.
PYTHON_RELEASE_DATES = {
    "3.14": date(2025, 10, 7),
    "3.15": date(2026, 10, 9),
    "3.16": date(2027, 10, 6),
}


@typechecked
def is_python_released(version: str, today: date | None = None) -> bool:
    """Whether a Python version is released. Versions newer than the known release dates are considered unreleased."""

    today = today or datetime.now(tz=timezone.utc).date()

    if release_date := PYTHON_RELEASE_DATES.get(version):
        return release_date <= today

    return Version(version) < min(Version(v) for v in PYTHON_RELEASE_DATES)
