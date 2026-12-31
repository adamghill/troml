from unittest.mock import patch

import pytest

from troml.classifiers import DependencyClassifier


@patch("typer.secho")
def test_django(secho):
    actual = set()

    DependencyClassifier(actual).handle("django>=4.2")

    assert "Framework :: Django" in actual
    assert "Framework :: Django :: 4.2" in actual


@patch("typer.secho")
def test_fastapi(secho):
    actual = set()

    DependencyClassifier(actual).handle("fastapi>=0.116.1")

    assert "Framework :: FastAPI" in actual


@patch("typer.secho")
def test_flask(secho):
    actual = set()

    DependencyClassifier(actual).handle("Flask>=3.1.2")

    assert "Framework :: Flask" in actual


@patch("typer.secho")
def test_django_cms(secho):
    actual = set()

    DependencyClassifier(actual).handle("django-cms>=5.0.2")

    assert "Framework :: Django CMS" in actual


@patch("typer.secho")
def test_unsupported(secho):
    actual = set()

    DependencyClassifier(actual).handle("nonexistent-package>=1.0.0")

    assert len(actual) == 0


@pytest.mark.parametrize(
    ("specifier", "expected"),
    [
        (">=3.11,<3.14", {"3.11", "3.12", "3.13"}),
        (">=3.11,<=3.13", {"3.11", "3.12", "3.13"}),
        (">=3.12.4,<3.13", {"3.12"}),
        (">=3.12,<3.13.2", {"3.12", "3.13"}),
        (">=3.11,<3.14,!=3.12.*", {"3.11", "3.13"}),
        (">=3.11,<3.13,!=3.12.1", {"3.11", "3.12"}),
        (">=3.12,!=3.12.0,<3.13", {"3.12"}),
        (">=3.12,!=3.12.*,<3.14", {"3.13"}),
        ("==3.12.*", {"3.12"}),
        ("==3.12.4", {"3.12"}),
        ("~=3.12.1", {"3.12"}),
    ],
)
@patch("typer.secho")
def test_python_specifiers(secho, specifier, expected):
    actual = set()

    DependencyClassifier(actual).handle(f"Python{specifier}")

    prefix = "Programming Language :: Python"
    assert actual == {f"{prefix} :: {version}" for version in expected}


@patch("typer.secho")
def test_django_upper_limit(secho):
    actual = set()

    DependencyClassifier(actual).handle("django>=5.1.1,<6.0")

    assert "Framework :: Django :: 5.1" in actual
    assert "Framework :: Django :: 5.2" in actual
    assert "Framework :: Django :: 6.0" not in actual


@pytest.mark.parametrize("specifier", ["", "<6.0", "!=5.0"])
@patch("typer.secho")
def test_no_versions_without_minimum(secho, specifier):
    actual = set()

    DependencyClassifier(actual).handle(f"django{specifier}")

    assert actual == {"Framework :: Django"}


@patch("typer.secho")
def test_major_versions_only_without_minor_versions(secho):
    actual = set()

    DependencyClassifier(actual).handle("django>=5.2")
    DependencyClassifier(actual).handle("pydantic>=2.1")

    assert "Framework :: Django :: 6.0" in actual
    assert "Framework :: Django :: 6" not in actual
    assert "Framework :: Pydantic :: 2" in actual
