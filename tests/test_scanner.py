from __future__ import annotations

from pathlib import Path

from repoready.scanner import scan_repository


def test_scan_detects_missing_launch_basics(tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text("# Tiny\n\nUsage soon.\n", encoding="utf-8")

    report = scan_repository(tmp_path)

    assert report.score < report.max_score
    assert any(finding.check_id == "license" and finding.severity == "fail" for finding in report.findings)
    assert any(finding.check_id == "tests" and finding.severity == "fail" for finding in report.findings)


def test_scan_rewards_complete_minimal_python_repo(tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text(
        "# Demo\n\nInstallation\n\n```bash\npip install demo\n```\n\nQuick Start\n\nUsage\n\nExamples\n\nContributing\n\nLicense\n",
        encoding="utf-8",
    )
    (tmp_path / "LICENSE").write_text("MIT\n", encoding="utf-8")
    (tmp_path / ".gitignore").write_text(".env\n__pycache__\ndist\n", encoding="utf-8")
    (tmp_path / "pyproject.toml").write_text('[project]\ndescription = "demo"\nlicense = "MIT"\n', encoding="utf-8")
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_demo.py").write_text("def test_demo():\n    assert True\n", encoding="utf-8")
    (tmp_path / ".github" / "workflows").mkdir(parents=True)
    (tmp_path / ".github" / "workflows" / "ci.yml").write_text("name: CI\n", encoding="utf-8")
    (tmp_path / "examples").mkdir()
    (tmp_path / "examples" / "README.md").write_text("Example\n", encoding="utf-8")
    (tmp_path / "CONTRIBUTING.md").write_text("Contribute\n", encoding="utf-8")
    (tmp_path / "CHANGELOG.md").write_text("Changes\n", encoding="utf-8")
    (tmp_path / ".github" / "ISSUE_TEMPLATE").mkdir()
    (tmp_path / ".github" / "ISSUE_TEMPLATE" / "bug_report.md").write_text("Bug\n", encoding="utf-8")
    (tmp_path / ".github" / "pull_request_template.md").write_text("PR\n", encoding="utf-8")

    report = scan_repository(tmp_path)

    assert report.percentage >= 90
    assert report.grade == "A"

