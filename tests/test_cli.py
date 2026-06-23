from __future__ import annotations

from pathlib import Path

from repoready.cli import main


def test_cli_writes_markdown_report(tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text("# Demo\n\nUsage\n", encoding="utf-8")
    output = tmp_path / "report.md"

    exit_code = main([str(tmp_path), "--format", "markdown", "--output", str(output)])

    assert exit_code == 0
    text = output.read_text(encoding="utf-8")
    assert "# RepoReady Report" in text
    assert "Score:" in text


def test_cli_min_score_fails_below_threshold(tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text("# Demo\n", encoding="utf-8")

    exit_code = main([str(tmp_path), "--min-score", "99"])

    assert exit_code == 2

