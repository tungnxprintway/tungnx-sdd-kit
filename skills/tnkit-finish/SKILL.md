---
name: tnkit-finish
description: Use when implementation is done and reviewed, before opening the pull request. Captures the lesson, archives the OpenSpec change, re-verifies the final diff and opens the PR.
---

# Finish work

Bridges Superpowers to Compound Engineering and back to OpenSpec. The order matters: the screen fixes, the lesson and the archive all edit files, so verification comes after them.

## 1. Preconditions

- On a feature branch, not the default branch.
- The OpenSpec change exists, and every step in its `tasks.md` is ticked. No change means the work skipped `tnkit-plan`: write the change now, from what the diff really does, before going on.
- The final review has no open Critical or Important finding. The proof is `Final review: clean at <SHA>` in the ledger, or the execution report in this conversation; ticked steps are not. Without either, go back to the execute skill on the ledger's `Mode:` line for its final review; with no ledger at all, use `requesting-code-review` on the whole branch. When code changed after that SHA, have that diff reviewed too.
- Collect the rulings and deferred items for the PR body: every `Ruling:` and `deferred` line of the ledger, `progress.md` in the folder that `bash ../subagent-driven-development/scripts/sdd-workspace openspec/changes/<change>/tasks.md` prints. The script's path is relative to this skill's directory; run it from the repository root. Without a ledger, take them from the execution report in this conversation; without either, say in the PR that they are not known.

## 2. Look at the screen

Only when the diff changes what people see and the UI skills are installed.

- Open the running page with `playwright-cli` at the sizes and themes the project supports. Look at the changed screen in its normal, empty, loading and error states, and keep the screenshots for the PR.
- Run `web-design-guidelines` on the changed files. For a new screen or a large change, also `impeccable critique` and `impeccable audit`.
- Fix what breaks use or accessibility now. List the rest in the PR. A finding that asks to change `DESIGN.md` or theme tokens is a question for the user, not a fix.

No way to run the page here means saying so in the PR, not skipping silently.

## 3. Lesson

Only when the work corrected a wrong belief: a failed approach, a real defect found in review, a document or first diagnosis that was wrong. Otherwise skip and say so.

Invoke `ce-compound` with `mode:non-interactive depth:lightweight <what was believed, what is true, the evidence>`.

It may also add a test, a lint rule or a coding standard. Read each one. Keep it only when it fails on the old behavior and fits the project's rules; otherwise remove it and mention it in the PR.

## 4. Archive

Skip only when more PRs of the same change follow.

Invoke `openspec-archive-change` and sync the specs. Read the diff of `openspec/specs/`: it must state the behavior that was built, not the behavior that was planned. A change with `skip_specs: true` has no specs to sync; check that the diff really changes no observable behavior.

## 5. Verify the final diff

Run on the final tree, after the last edit:

- `openspec validate --all --strict`
- The checks the project's instructions require before a push, plus the tests of the changed behavior.

Use `verification-before-completion`: report the commands and results you saw. A failure that also exists on the default branch is reported as such, with proof.

## 6. Pull request

Use `finishing-a-development-branch` and take its push-and-PR option without offering the others. Follow the repository's PR template. The body names the change, the evidence from step 5, the lesson if any, and the deferred items.

Once the PR is open, delete the ledger's folder from step 1, unless more PRs of the same change follow.

Do not merge. Report the PR link, the results, and what the user still has to decide. Then hand over as "Handing over" in `AGENTS.md` says. The user merges; give the commands for what may follow:

- Review comments: `receiving-code-review` with the PR number.
- `## Next changes` in the archived proposal, or the next epic of the PRD: `tnkit-plan` with its name, what it delivers and, for an epic, the PRD path. Say whether it must wait for this merge.
