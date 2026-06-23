# RepoReady Launch Plan

## Recommended Repository

- Name: `repoready`
- Description: `One-command launch readiness scorecard for open-source repositories.`
- Topics: `github`, `open-source`, `developer-tools`, `cli`, `ai-agents`, `repository-audit`, `readme`, `python`

## Release Notes

### v0.1.0

RepoReady is a local-first CLI that scans a repository and produces a launch readiness score across docs, packaging, CI, contribution paths, examples, and common publishing risks.

Highlights:

- Text, Markdown, and JSON reports
- CI-friendly score threshold
- Secret pattern and large-file warnings
- README, license, test, CI, issue template, PR template, and metadata checks
- Zero runtime dependencies

## Social Copy

### X

I shipped RepoReady: a tiny CLI that tells you whether a repo is actually ready to launch.

It checks README quality, installability, tests, CI, examples, templates, secret leaks, large files, and package metadata, then gives you a Markdown/JSON scorecard.

Built for the AI-agent era, where creating code is easy and shipping responsibly is the hard part.

### Hacker News

Show HN: RepoReady - a local CLI that scores whether your repo is ready to launch

I built RepoReady because AI coding agents make it very easy to generate a project, but still too easy to forget the launch basics: install path, examples, tests, CI, license, issue templates, contribution guide, and accidental secrets.

It is a zero-runtime-dependency Python CLI. It scans locally and emits text, Markdown, or JSON, so you can use it in CI before publishing a repository.

### Reddit

I made a small local-first CLI for checking whether a repo is ready to open-source.

It scores README/installability, tests, CI, examples, license, contributing docs, issue/PR templates, package metadata, secret-looking strings, and large files.

The motivation: AI agents can create repos quickly, but a lot of generated projects still miss the boring details that make a project trustworthy.

### Product Hunt Tagline

One-command launch readiness scorecard for open-source repositories.

## 7-Day Iteration Plan

Day 1: Publish v0.1.0, collect feedback from HN/Reddit/GitHub.
Day 2: Add language-specific check packs for Python and Node.
Day 3: Add `repoready fix --plan` with safe suggested patches.
Day 4: Add GitHub Actions annotation output.
Day 5: Add README quality scoring with examples of strong sections.
Day 6: Add benchmark against popular open-source repos.
Day 7: Publish v0.2.0 and a blog post: "The open-source launch checklist for AI-generated repos."

