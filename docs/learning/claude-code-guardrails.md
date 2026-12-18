# Claude Code guardrails: rules the repo enforces, not a prompt

## What we built
| Piece | File | What it does |
|---|---|---|
| Short CLAUDE.md | `CLAUDE.md` | Only facts Claude can't read from the code, each with its reason |
| Deny rules | `.claude/settings.json` | Claude can't read `.env` or kubeconfig files, run destructive git, merge PRs, push images or edit its own guardrails |
| One check script | `scripts/check.sh` | Lint, format and unit tests, in a few seconds |
| Same script in CI | `.github/workflows/ci.yml` (job "Checks (scripts/check.sh)") | Local and CI can't disagree |
| Stop hook | `.claude/hooks/on-stop.sh` | Runs the script when Claude says it's done; on failure exits 2 and Claude keeps working |
| CODEOWNERS | `.github/CODEOWNERS` | Changes to checks, tests, CI and `.claude/` need the owner |

## The concept in plain words
- **Instructions are suggestions; settings are enforcement.** A line in CLAUDE.md can be
  forgotten or outweighed. A deny rule, a hook or a failing CI job can't.
- **Defence in depth.** Deny rules stop the action on the laptop. The Stop hook stops
  "done" before the checks pass. CI repeats the checks on GitHub. CODEOWNERS stops
  anyone quietly weakening the checks themselves.
- **One definition of done.** `scripts/check.sh` is the only place that says which checks
  matter. CI, the hook and a human all call it.
- **Exit code 2.** For a Claude Code hook, 0 means pass, 2 means "blocked, read stderr
  and fix it", anything else means the hook itself is broken.

## Why
An AI agent works fast and confidently. The cheap failure is "says done, tests fail";
the expensive one is an action that can't be undone (`git reset --hard`, a force push,
a merge, reading a secret). Those are exactly what the deny rules and hook target.

## Trade-offs
- Deny rules match command text, so they are a seatbelt, not a security boundary.
  `git checkout .` isn't caught by `git checkout -- *`. CI and branch rules are the real gate.
- The Stop hook adds a few seconds to every finish. Slow checks (pip-audit, gitleaks,
  Trivy, CodeQL) stay in CI only, to keep it fast.
- The hook gives up after three failed tries, so an unfixable check (no network) can't
  loop forever. The cost is that Claude can still stop with failing checks, with a notice.
- CODEOWNERS only blocks a merge when the branch rule requires code-owner review. In a
  one-person repo that would block your own PRs (you can't approve yourself), so here it
  documents ownership and becomes a gate once there is a second reviewer.
- Renaming the CI jobs into one "Checks" job means the required checks in the ruleset
  must be updated, or every PR waits forever for checks that never run.

## Cost and availability
$0: no new services. The CI job replaces two existing jobs, so Actions minutes go down
slightly. Nothing here touches the running app.

## Talking points for a recruiter (60 seconds)
"I let an AI agent write code in this repo, so I made the guardrails mechanical. The agent
can't read secrets, rewrite git history, merge or publish: those are deny rules in a
settings file checked into the repo. Before it can say it's finished, a hook runs the same
check script CI runs, and if anything fails it gets the error and keeps going. The check
script, tests and CI files are owned in CODEOWNERS so nobody, human or AI, can quietly
weaken them. The CLAUDE.md is short on purpose: hard rules belong in tooling."

## Likely interview questions
1. **Why not just write the rules in CLAUDE.md?** It's context, not enforcement. Anything
   that must never happen should be a deny rule, hook or CI check.
2. **Why one check script?** So "works on my machine" and "CI is green" mean the same thing,
   and there's one place to change when a check is added.
3. **What can still go wrong?** Deny rules are string matches and can be bypassed by a
   differently written command. Branch protection and required checks on GitHub are the
   final gate, which is why they stay in place.
