from typer.testing import CliRunner

from troml import app

runner = CliRunner()


def test_no_command_runs_suggest(tmp_path, monkeypatch):
    pyproject_path = tmp_path / "pyproject.toml"
    content = '[project]\nname = "test"\nrequires-python = ">=3.13"\nclassifiers = []\n'
    pyproject_path.write_text(content)
    monkeypatch.chdir(tmp_path)

    actual = runner.invoke(app, [])

    assert actual.exit_code == 0
    assert "Suggested classifiers TOML" in actual.output
    assert "Programming Language :: Python :: 3.13" in actual.output

    # Suggestions are only written with `--fix`
    assert pyproject_path.read_text() == content


def test_command_does_not_run_default(tmp_path):
    (tmp_path / "pyproject.toml").write_text('[project]\nname = "test"\nclassifiers = []\n')

    actual = runner.invoke(app, ["check", str(tmp_path)])

    assert actual.exit_code == 0
    assert "No suggested classifiers" in actual.output
    assert "No classifier suggestions" not in actual.output


def test_check_with_suggestions(tmp_path):
    (tmp_path / "pyproject.toml").write_text(
        '[project]\nname = "test"\nrequires-python = ">=3.13"\nclassifiers = []\n'
    )

    actual = runner.invoke(app, ["check", str(tmp_path)])

    assert actual.exit_code == 1
    assert "There are suggested classifiers" in actual.output


OUTDATED = """[project]
name = "test"
requires-python = ">=3.13,<3.14"
classifiers = [
    "Programming Language :: Python",
    "Programming Language :: Python :: 3.13",
    "Programming Language :: Python :: 3.8",
]
"""


def test_check_with_outdated(tmp_path):
    (tmp_path / "pyproject.toml").write_text(OUTDATED)

    actual = runner.invoke(app, ["check", str(tmp_path)])

    assert actual.exit_code == 1
    assert "There are outdated classifiers" in actual.output
    assert "There are suggested classifiers" not in actual.output


def test_check_with_invalid(tmp_path):
    (tmp_path / "pyproject.toml").write_text(
        '[project]\nname = "test"\nclassifiers = ["Framework :: Djangoo"]\n'
    )

    actual = runner.invoke(app, ["check", str(tmp_path)])

    assert actual.exit_code == 1
    assert "There are invalid classifiers" in actual.output


def test_fix_keeps_outdated(tmp_path):
    pyproject_path = tmp_path / "pyproject.toml"
    pyproject_path.write_text(OUTDATED)

    actual = runner.invoke(app, ["suggest", "--fix", str(tmp_path)])

    assert actual.exit_code == 0
    assert "--prune" in actual.output
    assert pyproject_path.read_text() == OUTDATED


def test_prune_without_fix_does_not_write(tmp_path):
    pyproject_path = tmp_path / "pyproject.toml"
    pyproject_path.write_text(OUTDATED)

    runner.invoke(app, ["suggest", "--prune", str(tmp_path)])

    assert pyproject_path.read_text() == OUTDATED


def test_fix_and_prune_removes_outdated(tmp_path):
    pyproject_path = tmp_path / "pyproject.toml"
    pyproject_path.write_text(OUTDATED)

    runner.invoke(app, ["suggest", "--fix", "--prune", str(tmp_path)])

    assert "3.8" not in pyproject_path.read_text()
    assert runner.invoke(app, ["check", str(tmp_path)]).exit_code == 0
