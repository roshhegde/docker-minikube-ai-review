# Phase 1: repository, branches and rules

## What we built
A repository with two long-lived branches (`develop` and `master`), a README, a `.gitignore`, and a CODEOWNERS file. Rules on the branches come next, in GitHub settings.

## The concept in plain words
- **Branch:** a separate line of changes. Work happens on a branch so that the main line stays safe.
- **`develop`:** where finished work lands and is tested in a non-production environment.
- **`master`:** what production runs. Only tested code gets here.
- **Pull request (PR):** a proposal to merge one branch into another. Others review it before it merges.
- **Branch protection:** GitHub's rule that blocks direct pushes and requires reviews and passing checks.
- **CODEOWNERS:** a file that says who must review changes to which files.

## Why this shape
Production stays stable because nothing reaches it without passing through `develop` and a review. The same image runs in both environments, so what we test is what we ship.

## Trade-off
Two long-lived branches add a step to every release. For one person, the step feels slow. We keep it because it is the pattern teams use, and it forces the habit of reviewing before merging.

## Talking points for a recruiter (60 seconds)
"I set up the repository like a production team would. Features go on feature branches, merge into `develop` through a reviewed PR, and `develop` is promoted to `master` only after review. Branch protection blocks direct pushes, so the main branch can't be changed by accident."

## Likely interview questions
1. **Why not commit straight to `master`?** A bad commit would go to production immediately. A PR gives a place for review and checks first.
2. **What's the difference between `merge` and `rebase`?** Merge keeps both histories and adds a merge commit. Rebase replays your commits on top of the target, giving a straight line. Either way the content is the same.
3. **What does CODEOWNERS do?** It makes GitHub request review from the named owners automatically for the files they own.
