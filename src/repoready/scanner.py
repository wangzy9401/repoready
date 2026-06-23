from __future__ import annotations

from pathlib import Path

from .checks import discover_checks
from .models import Report


def scan_repository(path: str | Path) -> Report:
    """Run all readiness checks against a repository path."""

    root = Path(path).expanduser().resolve()
    if not root.exists():
        raise FileNotFoundError(f"Repository path does not exist: {root}")
    if not root.is_dir():
        raise NotADirectoryError(f"Repository path is not a directory: {root}")

    findings = [check(root) for check in discover_checks()]
    score = sum(finding.points for finding in findings)
    max_score = sum(finding.max_points for finding in findings)
    return Report(root=root, score=score, max_score=max_score, findings=findings)

