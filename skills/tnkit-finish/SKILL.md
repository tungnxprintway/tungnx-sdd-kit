---
name: tnkit-finish
description: Use when implementation is done and reviewed, before opening the pull request. Checks security, captures the lesson, archives the OpenSpec change, re-verifies the final diff and opens the PR.
---

# Finish work

Bridges Superpowers to Compound Engineering and back to OpenSpec. The order matters: fixes, the lesson and the archive all edit files, so verification comes after them.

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

## 3. Security and reach

Commit first: both read the branch's diff.

- **The diff touches sign-in, permissions, secrets, a query or command built from input, file paths, or an endpoint others reach:** have a fresh subagent run `pr-security-review` on the branch. Fix every finding it keeps, each with a test that fails first. Not sure whether the condition holds means it does.
- **Code outside the diff or another repository relies on what changed:** the PR needs the fact that makes it safe, and its proof. `tnkit-plan` had it from `blast-radius`; run that skill now when it did not, or when the diff went beyond the plan.

Neither applies: say so in one line, and go on.

## 4. Lesson

Only when the work corrected a wrong belief: a failed approach, a real defect found in review, a document or first diagnosis that was wrong. Otherwise skip and say so.

Search `docs/solutions/` for the same cause first.

- **First time:** invoke `ce-compound` with `mode:non-interactive depth:lightweight <what was believed, what is true, the evidence>`.
- **It is already there:** the note did not hold, so a second note will not either. Make the mistake impossible or make it fail. Take the first that fits: a design or type in which it cannot be written, a lint rule whose message names the right way, a test. Show that the check fails on the old mistake. Then update the lesson to name the check. When the check is work of its own, list it as a deferred item instead of leaving it out.

`ce-compound` may also add a test, a lint rule or a coding standard. Read each one. Keep it only when it fails on the old behavior and fits the project's rules; otherwise remove it and mention it in the PR.

## 5. Archive

Skip only when more PRs of the same change follow.

Invoke `openspec-archive-change` and sync the specs. Read the diff of `openspec/specs/`: it must state the behavior that was built, not the behavior that was planned. A change with `skip_specs: true` has no specs to sync; check that the diff really changes no observable behavior.

## 6. Verify the final diff

Run on the final tree, after the last edit:

- `openspec validate --all --strict`
- The checks the project's instructions require before a push, plus the tests of the changed behavior.

Use `verification-before-completion`: report the commands and results you saw. A failure that also exists on the default branch is reported as such, with proof.

## 7. Pull request

1. **Read `tnkit-writing`.** Run its `writing.py commits` and reword what it names.
2. **Write the body** in its blocks, into a file outside the repository:
   - Acceptance criteria: the scenarios of the change's specs, each with the evidence from step 6.
   - Decisions: the rulings with what each costs if wrong, the deferred items, the lesson.
   - Risk: the door and the blast radius, with the proven fact from step 3.

   A PR template of the project adds its own parts; it does not remove these.
3. **Push and open it:** `git push -u origin HEAD`, then `gh pr create --title "…" --body-file <file>`. A rejected push means the branch moved: look at what is there. NEVER force it without the user's word.
4. **Post the author notes**, as `references/comments.md` of `tnkit-writing` says.

Once the PR is open, delete the ledger's folder from step 1, unless more PRs of the same change follow. Leave the branch and its checkout: review comments get fixed there.

NEVER merge here. Report the PR link, its Risk block in one or two lines, the results, and what the user still has to decide. Then hand over as "Handing over" in `AGENTS.md` says:

- To merge: the answer `merge`, or `tnkit-ship merge <pr>` in a new session.
- Review comments: `receiving-code-review` with the PR number.
- `## Next changes` in the archived proposal, or the next part or epic: `tnkit-plan` with its name, what it delivers and its source, the map's number or the PRD path. Say whether it must wait for this merge.
