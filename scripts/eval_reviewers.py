"""Score local models as PR reviewers on labelled cases.

Each case is a folder under eval/cases/ with:
  diff.patch     the unified diff to review
  expected.json  {"clean": bool, "keywords": [str, ...]}

For every model we run several trials per case and report:
  - catch rate: bug cases where the review mentions a keyword, per trial
  - pass^k on bug cases: every trial caught the bug (consistency)
  - false alarm rate: clean cases where the review is not "No issues found"

Standard library only. Needs a running Ollama (default http://localhost:11434).
Method follows Anthropic's evals guidance: several trials per task, a deterministic
grader first, and repeated runs because infrastructure noise moves scores.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from scripts import ai_review as ar

NO_ISSUES = "No issues found in this diff."


def grade(expected: dict, review: str) -> bool:
    """Return True if the review passes the expectation for this case.

    Clean cases pass only when the reviewer answers exactly "No issues found".
    Bug cases pass when any expected keyword appears in the review (case-insensitive).
    """
    text = review.strip()
    if expected["clean"]:
        return text == NO_ISSUES
    lowered = text.lower()
    return any(k.lower() in lowered for k in expected["keywords"])


def load_cases(root: Path) -> list[tuple[str, str, dict]]:
    cases = []
    for folder in sorted(p for p in root.iterdir() if p.is_dir()):
        diff = (folder / "diff.patch").read_text()
        expected = json.loads((folder / "expected.json").read_text())
        cases.append((folder.name, diff, expected))
    return cases


def run_model(model: str, url: str, cases, trials: int) -> dict:
    results: dict[str, list[bool]] = {}
    for index, (name, diff, expected) in enumerate(cases, start=1):
        outcomes = []
        for trial in range(1, trials + 1):
            print(
                f"[{model}] case {index}/{len(cases)} {name} trial {trial}/{trials} ...",
                flush=True,
            )
            review = ar.call_ollama(url, model, ar.build_prompt(diff), ar.SYSTEM_PROMPT)
            outcomes.append(grade(expected, review))
        print(f"[{model}] {name}: {outcomes}", flush=True)
        results[name] = outcomes
    return results


def summarise(results: dict[str, list[bool]], cases) -> dict:
    bug = [n for n, _, e in cases if not e["clean"]]
    clean = [n for n, _, e in cases if e["clean"]]
    trials = len(next(iter(results.values())))
    caught = sum(sum(results[n]) for n in bug)
    all_caught = sum(all(results[n]) for n in bug)
    false_alarms = sum(sum(not ok for ok in results[n]) for n in clean)
    return {
        "catch_rate": caught / (len(bug) * trials) if bug else None,
        "pass_k_bugs": f"{all_caught}/{len(bug)}",
        "false_alarm_rate": false_alarms / (len(clean) * trials) if clean else None,
        "trials_per_case": trials,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--cases", default="eval/cases", type=Path)
    parser.add_argument("--models", nargs="+", required=True)
    parser.add_argument("--trials", type=int, default=3)
    parser.add_argument("--ollama-url", default=ar.DEFAULT_OLLAMA_URL)
    args = parser.parse_args(argv)

    cases = load_cases(args.cases)
    for model in args.models:
        results = run_model(model, args.ollama_url, cases, args.trials)
        print(json.dumps({"model": model, **summarise(results, cases)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
