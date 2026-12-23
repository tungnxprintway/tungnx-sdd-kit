---
name: sdd-finish
description: Use when implementation is done and reviewed, before opening the pull request. Captures the lesson, archives the OpenSpec change, re-verifies the final diff and opens the PR.
---

# Finish work

Bridges Superpowers to Compound Engineering and back to OpenSpec. The order matters: the lesson and the archive both edit files, so verification comes after them.

## 1. Preconditions

- On a feature branch, not the default branch.
- A change exists: every step in its `tasks.md` is ticked, and the final review has no open Critical or Important finding.
- Keep the rulings and deferred items from the execution report. Superpowers deletes its ledger after a clean review, so they go in the PR body now or are lost.

## 2. Lesson

Only when the work corrected a wrong belief: a failed approach, a real defect found in review, a document or first diagnosis that was wrong. Otherwise skip and say so.

Invoke `ce-compound` with `mode:non-interactive depth:lightweight <what was believed, what is true, the evidence>`.

It may also add a test, a lint rule or a coding standard. Read each one. Keep it only when it fails on the old behavior and fits the project's rules; otherwise remove it and mention it in the PR.

## 3. Archive

Skip without a change, or when more PRs of the same change follow.

Invoke `openspec-archive-change` and sync the specs. Read the diff of `openspec/specs/`: it must state the behavior that was built, not the behavior that was planned.

## 4. Verify the final diff

Run on the final tree, after the last edit:

- `openspec validate --all --strict`
- The checks the project's instructions require before a push, plus the tests of the changed behavior.

Use `verification-before-completion`: report the commands and results you saw. A failure that also exists on the default branch is reported as such, with proof.

## 5. Pull request

Use `finishing-a-development-branch` and take its push-and-PR option without offering the others. Follow the repository's PR template. The body names the change, the evidence from step 4, the lesson if any, and the deferred items.

Do not merge. Report the PR link, the results, and what the user still has to decide.
