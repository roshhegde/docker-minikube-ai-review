# Notes for Claude

Only what the code doesn't show. Hard rules live in `.claude/settings.json`
(deny rules, Stop hook), CI and CODEOWNERS, not here.

- "Done" means `bash scripts/check.sh` passes. CI runs the same script, and the
  Stop hook runs it before you finish. Install once with
  `pip install -r requirements-dev.txt`. Call ruff and pytest through `python -m`,
  because a different ruff on PATH flags rules the pinned 0.8.4 doesn't.
- Branch from `develop` and open pull requests into `develop`. `develop` deploys
  to the Minikube `dev` namespace and `master` is production, so `master` only
  changes through a reviewed PR from `develop`.
- The project runs at $0. Don't add paid APIs, cloud resources or secrets; the
  AI reviewer uses Ollama inside GitHub Actions for that reason.
- The AI review comment is advisory. Keep it from approving or failing a PR,
  because a 7B local model makes false alarms (see `eval/`).
- The names of CI jobs are required checks in the `develop` and `Master`
  rulesets on GitHub. Renaming a job blocks every PR until the ruleset is
  updated, so say so in the PR when you rename one.
- Each phase adds a short note in `docs/learning/` (concept, why, trade-off,
  interview talking points), because the owner uses this repo to learn and to
  explain it in interviews.
