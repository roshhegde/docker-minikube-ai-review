"""AI pull request reviewer.

Reads the diff between the base branch and the PR head, sends it to a local
model through Ollama, and posts (or updates) one advisory comment on the PR.
Standard library only, so CI needs no extra installs.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import urllib.request

MARKER = "<!-- ai-review -->"
DEFAULT_MODEL = "llama3.2:3b"
DEFAULT_OLLAMA_URL = "http://localhost:11434"
DEFAULT_MAX_DIFF_BYTES = 30_000
EXCLUDED_NAMES = {
    "poetry.lock",
    "Pipfile.lock",
    "package-lock.json",
    "requirements.lock",
}
EXCLUDED_SUFFIXES = (
    ".lock",
    ".bundle",
    ".json",
    ".png",
    ".jpg",
    ".gif",
    ".svg",
    ".ico",
    ".pdf",
)
NO_CODE_MESSAGE = "No reviewable code changes in this PR (only documentation, lock files or data files)."

SYSTEM_PROMPT = """You are a careful code reviewer for a small Python and Kubernetes learning project.
Review only the changed lines in the diff you are given.
Report only real problems: bugs, security issues, error handling that can crash the service,
missing tests for new behaviour, and risky configuration.
Do not comment on style, naming or formatting. Do not invent problems.
Answer in Markdown as a bullet list. Each bullet has this form:
- [severity] path/to/file.py:line - what is wrong and how to fix it
where severity is one of: high, medium, low.
If you find no real problems, answer with exactly: No issues found in this diff."""


def split_diff(diff_text: str) -> list[str]:
    """Split a unified diff into one chunk per file, keeping each 'diff --git' header."""
    chunks: list[str] = []
    current: list[str] = []
    for line in diff_text.splitlines(keepends=True):
        if line.startswith("diff --git "):
            if current:
                chunks.append("".join(current))
            current = [line]
        else:
            current.append(line)
    if current:
        chunks.append("".join(current))
    return chunks


def file_path_from_chunk(chunk: str) -> str:
    """Return the new path from a 'diff --git a/x b/y' header line."""
    header = chunk.splitlines()[0]
    parts = header.split(" b/", 1)
    return parts[1].strip() if len(parts) == 2 else header


def is_reviewable(path: str) -> bool:
    if path.rsplit("/", 1)[-1] in EXCLUDED_NAMES:
        return False
    return not path.endswith(EXCLUDED_SUFFIXES)


def filter_diff(diff_text: str, max_bytes: int) -> tuple[str, list[str]]:
    """Keep reviewable files, cap the size, and return (diff text, skipped paths)."""
    kept: list[str] = []
    skipped: list[str] = []
    for chunk in split_diff(diff_text):
        path = file_path_from_chunk(chunk)
        if is_reviewable(path):
            kept.append(chunk)
        else:
            skipped.append(path)
    text = "".join(kept)
    encoded = text.encode("utf-8")
    if len(encoded) > max_bytes:
        text = encoded[:max_bytes].decode("utf-8", errors="ignore")
        text += f"\n[diff truncated to the first {max_bytes} bytes]\n"
    return text, skipped


def get_diff(base_ref: str) -> str:
    """Return the diff of everything the PR adds on top of the base branch."""
    result = subprocess.run(
        ["git", "diff", "--unified=3", f"{base_ref}...HEAD"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=True,
    )
    return result.stdout


def build_prompt(diff_text: str) -> str:
    return f"Here is the diff of the pull request:\n\n```diff\n{diff_text}\n```"


def call_ollama(url: str, model: str, prompt: str, system: str) -> str:
    body = json.dumps(
        {
            "model": model,
            "system": system,
            "prompt": prompt,
            "stream": False,
            # Ollama's default context is small; a diff needs more room.
            "options": {"temperature": 0.1, "num_ctx": 16384, "num_predict": 1200},
        }
    ).encode("utf-8")
    request = urllib.request.Request(
        f"{url.rstrip('/')}/api/generate",
        data=body,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=900) as response:
        data = json.loads(response.read().decode("utf-8"))
    print(
        f"model={model} prompt_tokens={data.get('prompt_eval_count')} output_tokens={data.get('eval_count')}"
    )
    return str(data["response"]).strip()


def build_comment(review: str, model: str, skipped: list[str], truncated: bool) -> str:
    lines = [MARKER, "## AI review (advisory)", "", review, "", "---"]
    lines.append(
        f"Model: `{model}`, running locally with Ollama. Advisory only: this review does not "
        "approve, block or merge anything."
    )
    if skipped:
        lines.append("Not reviewed: " + ", ".join(f"`{path}`" for path in skipped[:20]))
    if truncated:
        lines.append(
            "The diff was longer than the review limit, so only its first part was reviewed."
        )
    return "\n".join(lines) + "\n"


def github_api(method: str, path: str, token: str, payload: dict | None = None):
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    request = urllib.request.Request(
        f"https://api.github.com{path}",
        data=data,
        method=method,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "Content-Type": "application/json",
        },
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        raw = response.read().decode("utf-8")
    return json.loads(raw) if raw else None


def upsert_comment(repo: str, pr_number: str, token: str, body: str) -> str:
    """Update the review comment from an earlier run, or create it on the first run."""
    comments = (
        github_api(
            "GET", f"/repos/{repo}/issues/{pr_number}/comments?per_page=100", token
        )
        or []
    )
    for comment in comments:
        if MARKER in (comment.get("body") or ""):
            github_api(
                "PATCH",
                f"/repos/{repo}/issues/comments/{comment['id']}",
                token,
                {"body": body},
            )
            return "updated"
    github_api(
        "POST", f"/repos/{repo}/issues/{pr_number}/comments", token, {"body": body}
    )
    return "created"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Review a pull request diff with a local model."
    )
    parser.add_argument("--base", default=os.environ.get("BASE_REF", "origin/develop"))
    parser.add_argument(
        "--model", default=os.environ.get("REVIEW_MODEL", DEFAULT_MODEL)
    )
    parser.add_argument(
        "--ollama-url", default=os.environ.get("OLLAMA_URL", DEFAULT_OLLAMA_URL)
    )
    parser.add_argument(
        "--max-bytes",
        type=int,
        default=int(os.environ.get("REVIEW_MAX_DIFF_BYTES", DEFAULT_MAX_DIFF_BYTES)),
    )
    parser.add_argument(
        "--dry-run", action="store_true", help="print the comment instead of posting it"
    )
    args = parser.parse_args(argv)

    text, skipped = filter_diff(get_diff(args.base), args.max_bytes)
    if text.strip():
        review = call_ollama(
            args.ollama_url, args.model, build_prompt(text), SYSTEM_PROMPT
        )
    else:
        review = NO_CODE_MESSAGE
    body = build_comment(review, args.model, skipped, "[diff truncated" in text)

    if args.dry_run:
        print(body)
        return 0
    print(
        upsert_comment(
            os.environ["REPO"], os.environ["PR_NUMBER"], os.environ["GH_TOKEN"], body
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
