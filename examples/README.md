# Examples

Run RepoReady against this repository:

```bash
repoready . --format markdown --output repoready-report.md
```

Use it as a CI quality gate:

```bash
repoready . --min-score 80 --fail-on-findings
```

