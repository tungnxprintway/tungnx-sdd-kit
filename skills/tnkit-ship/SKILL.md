---
name: tnkit-ship
description: Use when the user orders a merge or a deploy - "merge", "merge PR 12", "merge cả 4", "deploy production", "merge và deploy prod". Proves the PR on the newest base branch before merging, and deploys only the environment the user named. Never start it without that order.
---

# Merge and deploy

Two orders, never one. Do exactly what was ordered, then stop.

| The user says | Do | Then |
|---|---|---|
| `merge` | section 1 | Report the new commit on the base branch. NEVER deploy |
| `deploy <environment>` | section 2 | Report what runs there now |
| `merge và deploy <environment>` | section 1, then section 2 | Stop at the first step that fails |

- An approved plan, a finished review or a green check is not an order to merge.
- `deploy` without an environment: ask which one. NEVER take the default of a workflow or a script.
- Which PR is not clear: ask. "All" or a number of PRs means those opened in this conversation.

## 1. Merge

Several PRs go one at a time, each prepared after the one before it has landed, a blocker before what it blocks.

1. **Read the PR's Risk block.** Not there: add it as `tnkit-writing` says, and show it to the user before going on. A one-way door or 🔴 that the user has not seen in this conversation: say it in one line and wait for a yes.
2. **Prepare**, from the repository, with the script's path relative to this skill's directory:

   ```bash
   python3 scripts/ship.py prepare <pr>
   ```

   It refuses a closed or draft PR, a review that asks for changes, a failed or running check, and a conflict with the newest base.
3. **Prove it.** Two PRs that are each green, without a conflict, can still break each other.
   - `Behind: 0`: the head already contains the newest base. The PR's own evidence counts, when it names this head. Otherwise run the checks now.
   - A `Folder`: it holds the PR merged with the newest base. Set it up as the project's instructions say, and run there the checks they require before a push, plus the tests of what the PR changed and of what came in from the base. Read the output.
   - A failure that also happens on the base alone is reported as such, with proof. Any other failure stops the merge.
4. **Land** with the two commits `prepare` printed. Add `--method` when the repository allows several, as the project's rules say:

   ```bash
   python3 scripts/ship.py land <pr> --head <Head> --base <Base>
   ```

   It merges only when both are still the newest, and removes the folder. When either has moved, go back to step 2.
5. Update the Status block of the PR: `✅ Merged · <commit>`.

When a PR is refused or fails: remove the folder with `ship.py clean <pr>`, leave the PR open, and say what broke. Fixing it is work on the PR's branch: `receiving-code-review` for comments, `systematic-debugging` for a failure, then new evidence and a new order to merge. For a conflict, bring the newest base into the branch the way the project does and rerun its checks.

NEVER merge around the script, resolve a conflict in its folder, or turn off a check to get through.

## 2. Deploy

1. **Read the project's deploy runbook** and follow it: its command, its order between repositories, its gates. No runbook: say so and stop.
2. **Name the commit.** What goes out is the newest commit of the base branch, or the one the user named. After a merge by rebase or squash it is a new commit: a check that was green on the PR's branch says nothing about it.
3. **Wait for the gate on that exact commit**, when the project has one. `gh run list --commit <sha>` shows its runs. Red or missing: stop and report.
4. **Deploy** to the environment the user named, and only there. Pass it explicitly. Say before you start which commit goes where, and which one runs there now.
5. **Verify** what the runbook names, and look at the changed behavior itself in that environment, read only. A finished job is not a working deploy.

NEVER use `force`, or any other switch that skips a gate, unless the user asked for it in this conversation knowing which gate it skips.

When the deploy or its check fails, stop and report: the step, the output, what runs there now, and the recovery the runbook gives. Roll back on your own only when the runbook says so.

## 3. Report

A few lines: what was merged and its commit, what was deployed where, the checks you saw, and what is left. When `## Next changes` in the archived proposal names a change this one blocked, give the command to plan it.
