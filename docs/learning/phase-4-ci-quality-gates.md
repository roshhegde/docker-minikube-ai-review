# Phase 4: CI quality gates

## What we built
A GitHub Actions workflow that runs on every pull request, plus CodeQL code scanning and Dependabot updates. A pull request can't merge once these are required checks (set in the branch rules).

## The checks and what each one catches
| Check | Tool | Catches |
|---|---|---|
| Unit tests | pytest | Broken behavior |
| Lint and format | ruff | Bugs and style drift before review |
| Dependency vulnerabilities | pip-audit | Known CVEs in pinned packages |
| Secrets in code | gitleaks | Passwords or keys committed by mistake |
| Image vulnerabilities | Trivy | CVEs in the built image, including the base OS |
| Code scanning | CodeQL | Security bugs in our Python code, such as injection |
| Dependency updates | Dependabot | Outdated packages and actions |

## The concept in plain words
- **CI (continuous integration):** every change is built and tested automatically, so problems show up before merge.
- **Required status check:** a check that GitHub forces to pass before a merge button works.
- **Shift left:** find problems as early as possible. A failed test on a PR costs minutes; a bug in production costs much more.

## Trade-off
Checks add minutes to every PR. We keep the slow ones (image scan) on PRs anyway, because that's where a fix is cheapest.

## Talking points for a recruiter (60 seconds)
"Every pull request runs unit tests, lint, a secret scan, dependency and image vulnerability scans, and CodeQL. Dependabot keeps dependencies current. Those checks are required, so a change can't merge until they pass. Human review and an AI reviewer sit on top."

## Likely interview questions
1. **What's the difference between SAST and image scanning?** SAST (CodeQL here) reads our source code for security bugs. Image scanning checks the packaged result for known vulnerabilities in the packages inside it.
2. **Why scan dependencies separately?** Our code can be perfect and still use a library with a known CVE. Dependency scanning catches that.
3. **Why does CI run on pull requests, not just on merge?** So a broken change is caught before it reaches develop.
