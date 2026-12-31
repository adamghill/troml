import pytest

from troml.linter import get_invalid_classifiers, get_outdated_classifiers

PYTHON = "Programming Language :: Python"


def test_outdated_python():
    classifiers = [
        PYTHON,
        f"{PYTHON} :: 3",
        f"{PYTHON} :: 3 :: Only",
        f"{PYTHON} :: 3.8",
        f"{PYTHON} :: 3.13",
    ]
    data = {"project": {"requires-python": ">=3.13"}}

    assert get_outdated_classifiers(classifiers, data) == [f"{PYTHON} :: 3.8"]


def test_outdated_dependency():
    classifiers = [
        "Framework :: Django",
        "Framework :: Django :: 3.2",
        "Framework :: Django :: 5.2",
    ]
    data = {"project": {"dependencies": ["django>=4.2"]}}

    assert get_outdated_classifiers(classifiers, data) == ["Framework :: Django :: 3.2"]


def test_not_outdated_without_requirement():
    classifiers = [f"{PYTHON} :: 3.8", "Framework :: Django :: 3.2"]

    assert get_outdated_classifiers(classifiers, {"project": {}}) == []


def test_not_outdated_if_any_requirement_supports_it():
    classifiers = ["Framework :: Django :: 4.2", "Framework :: Django :: 3.2"]
    dependencies = ["django>=4.2; python_version<'3.12'", "django>=5.2; python_version>='3.12'"]
    data = {"project": {"dependencies": dependencies}}

    assert get_outdated_classifiers(classifiers, data) == ["Framework :: Django :: 3.2"]


def test_unreleased_python_is_not_outdated():
    data = {"project": {"requires-python": ">=3.13"}}

    assert get_outdated_classifiers([f"{PYTHON} :: 3.16"], data) == []


def test_invalid(capsys):
    classifiers = ["Framework :: Django", "Framework :: Djangoo", "Private :: Do Not Upload"]

    assert get_invalid_classifiers(classifiers) == ["Framework :: Djangoo"]
    assert "did you mean Framework :: Django?" in capsys.readouterr().out


def test_deprecated_is_not_invalid():
    assert get_invalid_classifiers(["Framework :: Django CMS :: 4.2"]) == []


@pytest.mark.parametrize("classifier", ["Framework :: Django :: 99.0", f"{PYTHON} :: 3.99"])
def test_unknown_version_is_not_invalid(classifier):
    assert get_invalid_classifiers([classifier]) == []


@pytest.mark.parametrize("classifier", ["Framework :: Djangoo :: 5.2", "Framework :: Flask :: 3.0"])
def test_version_of_classifier_without_versions_is_invalid(classifier):
    assert get_invalid_classifiers([classifier]) == [classifier]
