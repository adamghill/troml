from datetime import date
from unittest.mock import patch

import pytest

from troml.classifiers import DependencyClassifier
from troml.python_versions import is_python_released


@pytest.mark.parametrize(
    ("version", "today", "expected"),
    [
        ("3", date(2026, 1, 1), True),
        ("3.9", date(2026, 1, 1), True),
        ("3.13", date(2026, 1, 1), True),
        ("3.15", date(2026, 10, 8), False),
        ("3.15", date(2026, 10, 9), True),
        ("3.99", date(2026, 1, 1), False),
    ],
)
def test_is_python_released(version, today, expected):
    assert is_python_released(version, today=today) is expected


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
