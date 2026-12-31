from datetime import date
from unittest.mock import patch

import pytest

from troml.classifiers import DependencyClassifier
from troml.release_dates import is_released


@pytest.mark.parametrize(
    ("name", "version", "today", "expected"),
    [
        ("Python", "3.9", date(2026, 1, 1), True),
        ("Python", "3.13", date(2026, 1, 1), True),
        ("Python", "3.15", date(2026, 10, 8), False),
        ("Python", "3.15", date(2026, 10, 9), True),
        ("Python", "3.99", date(2026, 1, 1), False),
        ("Django", "4.2", date(2025, 9, 11), True),
        ("django", "6.0", date(2025, 12, 2), False),
        ("django", "6.0", date(2025, 12, 3), True),
        ("django", "99.0", date(2026, 1, 1), False),
        # There are no release dates for other dependencies
        ("django-cms", "99.0", date(2026, 1, 1), True),
    ],
)
def test_is_released(name, version, today, expected):
    assert is_released(name, version, today=today) is expected


CLASSIFIERS = ["Programming Language :: Python :: 3.13", "Programming Language :: Python :: 3.99"]


@patch("troml.classifiers.trove_classifiers", CLASSIFIERS)
def test_unreleased_python_is_not_suggested():
    actual = set()

    DependencyClassifier(actual).handle("Python>=3.13")

    assert actual == {"Programming Language :: Python :: 3.13"}


@patch("troml.classifiers.trove_classifiers", CLASSIFIERS)
def test_existing_unreleased_python_is_kept():
    actual = {"Programming Language :: Python :: 3.99"}

    DependencyClassifier(actual).handle("Python>=3.13")

    assert actual == set(CLASSIFIERS)


@patch("typer.secho")
@patch(
    "troml.classifiers.trove_classifiers",
    ["Framework :: Django :: 5.2", "Framework :: Django :: 99.0"],
)
def test_unreleased_django_is_not_suggested(secho):
    actual = set()

    DependencyClassifier(actual).handle("django>=5.2")

    assert actual == {"Framework :: Django :: 5.2"}
