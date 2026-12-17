# Phase 6: AI pull request reviewer

## What we built
On every pull request, a GitHub Actions job reads the diff, asks a local model (Ollama, qwen2.5-coder:7b) to review it, and posts one advisory comment. The comment is updated on each push. The job never approves or merges anything.

## The concept in plain words
- **Diff:** the lines a PR adds or removes. Reviewing the diff, not the whole repo, keeps the input small and the review focused.
- **Advisory check:** a result that informs the reviewer without blocking the merge. Compare a required check, which blocks.
- **Local model with Ollama:** a language model that runs on the runner itself. No API key and no per-request cost, but it's slower and less capable than a hosted model.
- **Idempotent comment:** a hidden marker in the comment lets the job find its previous comment and update it, instead of posting a new one each push.
- **Fork guard:** pull requests from forks get a read-only token, so the job skips them rather than failing.

## What the reviewer checks and what it can't
It looks for bugs, security issues, risky error handling and missing tests in the changed lines. It can't see code outside the diff, run the app, or know the intent behind a change. That's why it's advisory and a human still reviews.

## Trade-off
Cost is $0, but the model is small, so it misses subtle problems, and a large diff takes minutes on a CPU runner. We cap the diff at 30 KB and say so in the comment. A hosted model (Anthropic API, about $0.002 per PR on Haiku) would be better and faster, and the same script can switch to it later.

## Talking points for a recruiter (60 seconds)
"Every PR gets an AI review. A GitHub Actions job sends the diff to a local model through Ollama, so it costs nothing. It posts one comment that updates on each push, and it's advisory: it never blocks or approves. Lock files and binaries are skipped, and the diff is capped with a note when it's cut. I chose a local model to keep cost at zero, and I know its limits, so a human still reviews."

## Likely interview questions
1. **Why not `pull_request_target` for the reviewer?** It runs with secrets and write access on untrusted code from forks. The reviewer uses `pull_request`, and skips forks.
2. **How do you stop the AI from approving bad code?** It has no approval permission, and it isn't a required check. Only a person can approve a merge.
3. **What's the trade-off of a local model?** Zero cost and no data leaves the runner, but lower quality and slower runs. A hosted model is the upgrade path.
