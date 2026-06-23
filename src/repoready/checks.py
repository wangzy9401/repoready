from __future__ import annotations

import json
import re
from collections.abc import Callable, Iterable
from pathlib import Path

from .models import Finding

Check = Callable[[Path], Finding]

README_SECTIONS = [
    "installation",
    "quick start",
    "usage",
    "examples",
    "contributing",
    "license",
]

SECRET_PATTERNS = {
    "OpenAI-style API key": re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b"),
    "GitHub token": re.compile(r"\bgh[pousr]_[A-Za-z0-9_]{20,}\b"),
    "AWS access key": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "Private key block": re.compile(r"-----BEGIN (RSA |OPENSSH |EC |DSA )?PRIVATE KEY-----"),
}

TEXT_SUFFIXES = {
    ".cfg",
    ".css",
    ".env",
    ".example",
    ".go",
    ".html",
    ".ini",
    ".js",
    ".json",
    ".jsx",
    ".md",
    ".py",
    ".rs",
    ".sh",
    ".toml",
    ".ts",
    ".tsx",
    ".txt",
    ".yaml",
    ".yml",
}


def discover_checks() -> list[Check]:
    return [
        check_readme,
        check_license,
        check_gitignore,
        check_project_manifest,
        check_tests,
        check_ci,
        check_examples,
        check_contributing,
        check_changelog,
        check_issue_templates,
        check_pr_template,
        check_secret_leaks,
        check_large_files,
        check_readme_installability,
        check_repo_metadata,
    ]


def check_readme(root: Path) -> Finding:
    readme = _first_existing(root, ["README.md", "readme.md"])
    if not readme:
        return _fail("readme", "README", 0, 12, "README.md is missing.", suggestion="Add a README with a concise value proposition, install steps, examples, and roadmap.")

    text = _read_text(readme).lower()
    missing = [section for section in README_SECTIONS if section not in text]
    points = max(4, 12 - len(missing))
    severity = "pass" if not missing else "warn"
    message = "README covers the expected launch sections." if not missing else f"README is missing: {', '.join(missing)}."
    return Finding("readme", "README", severity, points, 12, message, _relative(root, readme), "Add the missing sections so visitors can install and try the project quickly.")


def check_license(root: Path) -> Finding:
    license_file = _first_existing(root, ["LICENSE", "LICENSE.md"])
    if license_file:
        return _pass("license", "License", 8, "License file is present.", _relative(root, license_file))
    return _fail("license", "License", 0, 8, "No license file found.", suggestion="Add an OSI-approved license such as MIT or Apache-2.0.")


def check_gitignore(root: Path) -> Finding:
    gitignore = root / ".gitignore"
    if gitignore.exists():
        text = _read_text(gitignore)
        expected = [".env", "__pycache__", "node_modules", "dist"]
        found = sum(1 for item in expected if item in text)
        return Finding("gitignore", ".gitignore", "pass" if found >= 2 else "warn", 5 if found >= 2 else 3, 5, ".gitignore is present.", ".gitignore", "Include generated files, local env files, caches, and build outputs.")
    return _fail("gitignore", ".gitignore", 0, 5, ".gitignore is missing.", suggestion="Add a .gitignore before the first public commit.")


def check_project_manifest(root: Path) -> Finding:
    manifests = ["pyproject.toml", "package.json", "Cargo.toml", "go.mod", "deno.json", "uv.lock"]
    found = _first_existing(root, manifests)
    if found:
        return _pass("manifest", "Project Manifest", 8, f"Found {found.name}.", _relative(root, found))
    return _fail("manifest", "Project Manifest", 0, 8, "No package or project manifest found.", suggestion="Add pyproject.toml, package.json, Cargo.toml, or another language-specific manifest.")


def check_tests(root: Path) -> Finding:
    candidates = [root / "tests", root / "test"]
    files = [path for base in candidates if base.exists() for path in base.rglob("*") if path.is_file()]
    if files:
        return _pass("tests", "Tests", 10, f"Found {len(files)} test file(s).", _relative(root, files[0]))
    return _fail("tests", "Tests", 0, 10, "No tests directory found.", suggestion="Add focused tests for core behavior and CLI output.")


def check_ci(root: Path) -> Finding:
    workflow_dir = root / ".github" / "workflows"
    workflows = list(workflow_dir.glob("*.yml")) + list(workflow_dir.glob("*.yaml")) if workflow_dir.exists() else []
    if workflows:
        return _pass("ci", "GitHub Actions CI", 8, f"Found {len(workflows)} workflow file(s).", _relative(root, workflows[0]))
    return _fail("ci", "GitHub Actions CI", 0, 8, "No GitHub Actions workflow found.", suggestion="Add CI that installs the project and runs tests on pull requests.")


def check_examples(root: Path) -> Finding:
    examples = root / "examples"
    if examples.exists() and any(examples.rglob("*")):
        return _pass("examples", "Examples", 7, "Examples directory is present.", "examples")
    return _warn("examples", "Examples", 0, 7, "No examples found.", suggestion="Add copy-pasteable examples or sample input/output.")


def check_contributing(root: Path) -> Finding:
    file = _first_existing(root, ["CONTRIBUTING.md", ".github/CONTRIBUTING.md"])
    if file:
        return _pass("contributing", "Contributing Guide", 5, "Contributing guide is present.", _relative(root, file))
    return _warn("contributing", "Contributing Guide", 0, 5, "No contributing guide found.", suggestion="Tell first-time contributors how to set up, test, and submit changes.")


def check_changelog(root: Path) -> Finding:
    file = _first_existing(root, ["CHANGELOG.md", "changes.md"])
    if file:
        return _pass("changelog", "Changelog", 4, "Changelog is present.", _relative(root, file))
    return _warn("changelog", "Changelog", 0, 4, "No changelog found.", suggestion="Add a changelog so releases look maintained from day one.")


def check_issue_templates(root: Path) -> Finding:
    directory = root / ".github" / "ISSUE_TEMPLATE"
    files = list(directory.glob("*.md")) + list(directory.glob("*.yml")) + list(directory.glob("*.yaml")) if directory.exists() else []
    if files:
        return _pass("issue_templates", "Issue Templates", 4, "Issue templates are present.", _relative(root, files[0]))
    return _warn("issue_templates", "Issue Templates", 0, 4, "No issue templates found.", suggestion="Add bug report and feature request templates.")


def check_pr_template(root: Path) -> Finding:
    candidates = [".github/pull_request_template.md", "PULL_REQUEST_TEMPLATE.md"]
    file = _first_existing(root, candidates)
    if file:
        return _pass("pr_template", "Pull Request Template", 4, "Pull request template is present.", _relative(root, file))
    return _warn("pr_template", "Pull Request Template", 0, 4, "No pull request template found.", suggestion="Add a lightweight PR checklist.")


def check_secret_leaks(root: Path) -> Finding:
    matches: list[str] = []
    for file in _iter_text_files(root):
        if _is_ignored_path(file):
            continue
        text = _read_text(file)
        for label, pattern in SECRET_PATTERNS.items():
            if pattern.search(text):
                matches.append(f"{label} in {_relative(root, file)}")
                break
    if matches:
        return _fail("secrets", "Secret Scan", 0, 12, f"Potential secrets found: {'; '.join(matches[:5])}.", suggestion="Remove leaked credentials and rotate them before publishing.")
    return _pass("secrets", "Secret Scan", 12, "No obvious secret patterns found.")


def check_large_files(root: Path) -> Finding:
    large_files = []
    for file in root.rglob("*"):
        if file.is_file() and not _is_ignored_path(file) and file.stat().st_size > 5 * 1024 * 1024:
            large_files.append(_relative(root, file))
    if large_files:
        return _warn("large_files", "Large Files", 2, 5, f"Large files may bloat the repository: {', '.join(large_files[:5])}.", suggestion="Move large assets to releases, Git LFS, or examples with download scripts.")
    return _pass("large_files", "Large Files", 5, "No files larger than 5 MB found.")


def check_readme_installability(root: Path) -> Finding:
    readme = _first_existing(root, ["README.md", "readme.md"])
    if not readme:
        return _fail("installability", "Installability", 0, 6, "Cannot verify installability without README.", suggestion="Document installation and first-run commands.")
    text = _read_text(readme).lower()
    install_words = ["pip install", "npm install", "uv tool install", "cargo install", "go install", "brew install"]
    run_words = ["quick start", "usage", "repoready", "python -m", "npx", "docker run"]
    has_install = any(word in text for word in install_words)
    has_run = any(word in text for word in run_words)
    points = (3 if has_install else 0) + (3 if has_run else 0)
    if points == 6:
        return _pass("installability", "Installability", 6, "README includes install and run commands.", _relative(root, readme))
    return _warn("installability", "Installability", points, 6, "README install/run path is incomplete.", _relative(root, readme), "Add a one-command install and a one-command demo.")


def check_repo_metadata(root: Path) -> Finding:
    candidates = ["package.json", "pyproject.toml"]
    file = _first_existing(root, candidates)
    if not file:
        return _warn("metadata", "Package Metadata", 0, 4, "No package metadata file found.", suggestion="Add description, keywords, repository URL, and license.")

    text = _read_text(file).lower()
    required = ["description", "license"]
    if file.name == "package.json":
        data = _read_json(file)
        if isinstance(data, dict):
            ok = bool(data.get("description")) and bool(data.get("license"))
            return Finding("metadata", "Package Metadata", "pass" if ok else "warn", 4 if ok else 2, 4, "Package metadata is present." if ok else "Package metadata is incomplete.", _relative(root, file), "Add description and license fields.")
    present = sum(1 for item in required if item in text)
    return Finding("metadata", "Package Metadata", "pass" if present == len(required) else "warn", 4 if present == len(required) else 2, 4, "Package metadata is present." if present == len(required) else "Package metadata is incomplete.", _relative(root, file), "Add description and license metadata.")


def _first_existing(root: Path, candidates: Iterable[str]) -> Path | None:
    for candidate in candidates:
        path = root / candidate
        if path.exists():
            return path
    return None


def _iter_text_files(root: Path) -> Iterable[Path]:
    for file in root.rglob("*"):
        if file.is_file() and file.suffix.lower() in TEXT_SUFFIXES and file.stat().st_size <= 1_000_000:
            yield file


def _is_ignored_path(path: Path) -> bool:
    parts = set(path.parts)
    return bool(parts & {".git", ".venv", "venv", "node_modules", "dist", "build", "__pycache__", ".pytest_cache"})


def _read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return path.read_text(encoding="utf-8", errors="ignore")


def _read_json(path: Path) -> object | None:
    try:
        return json.loads(_read_text(path))
    except json.JSONDecodeError:
        return None


def _relative(root: Path, path: Path) -> str:
    return str(path.relative_to(root))


def _pass(check_id: str, title: str, max_points: int, message: str, path: str | None = None) -> Finding:
    return Finding(check_id, title, "pass", max_points, max_points, message, path)


def _warn(check_id: str, title: str, points: int, max_points: int, message: str, path: str | None = None, suggestion: str | None = None) -> Finding:
    return Finding(check_id, title, "warn", points, max_points, message, path, suggestion)


def _fail(check_id: str, title: str, points: int, max_points: int, message: str, path: str | None = None, suggestion: str | None = None) -> Finding:
    return Finding(check_id, title, "fail", points, max_points, message, path, suggestion)

