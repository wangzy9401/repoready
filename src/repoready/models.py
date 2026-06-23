from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

Severity = Literal["pass", "warn", "fail"]


@dataclass(frozen=True)
class Finding:
    """One check result in a repository readiness report."""

    check_id: str
    title: str
    severity: Severity
    points: int
    max_points: int
    message: str
    path: str | None = None
    suggestion: str | None = None


@dataclass
class Report:
    """A full readiness report for a repository."""

    root: Path
    score: int
    max_score: int
    findings: list[Finding] = field(default_factory=list)

    @property
    def percentage(self) -> float:
        if self.max_score == 0:
            return 0.0
        return round((self.score / self.max_score) * 100, 1)

    @property
    def grade(self) -> str:
        pct = self.percentage
        if pct >= 90:
            return "A"
        if pct >= 80:
            return "B"
        if pct >= 70:
            return "C"
        if pct >= 60:
            return "D"
        return "F"

    @property
    def is_ready(self) -> bool:
        return self.percentage >= 80 and not any(f.severity == "fail" for f in self.findings)

    def by_severity(self, severity: Severity) -> list[Finding]:
        return [finding for finding in self.findings if finding.severity == severity]

