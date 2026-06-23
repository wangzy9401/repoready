# Contributing

Thanks for helping make RepoReady useful.

## Local Setup

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
python -m pytest
```

If your environment does not use extras yet, install pytest directly:

```bash
python -m pip install pytest
python -m pip install -e .
```

## Development Guidelines

- Keep checks fast and local-first.
- Prefer clear suggestions over clever scoring.
- Add tests for every new check.
- Avoid mandatory network calls or paid API dependencies.

## Pull Requests

Please include:

- What changed
- Why it helps repository maintainers
- Before/after output when changing scoring or rendering
- Tests run locally

