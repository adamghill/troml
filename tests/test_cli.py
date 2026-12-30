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
