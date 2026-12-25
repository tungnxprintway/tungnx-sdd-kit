---
name: tnkit-execute
description: Use to execute an approved plan in parallel, when the user chose it or typed it - independent tasks run at the same time, each by a fresh agent in its own worktree, and land on the change's branch. For a short plan or a chain of tasks use executing-plans instead.
---

# Execute a plan in parallel

`tasks.md` is a graph, not a list. Every task whose blockers have landed can run now. You are the controller: you dispatch, merge, tick and decide. Implementer agents write the code.

Paths below are relative to this skill's directory; `SDD` is `../subagent-driven-development`. The change's checkout is the folder where the change's branch is checked out. Run every script by its absolute path from there.

## 1. Before the first task

- **The plan is approved.** The user naming this change in an execute command is the approval.
- **This agent can run subagents in the background.** If not, say so and use `executing-plans`.
- **The graph is usable:** `python3 ../tnkit-plan/scripts/graph.py openspec/changes/<change>/tasks.md`. Fix each problem it prints in `tasks.md` and commit. When `Widest` is 1 nothing can run in parallel: say so and use `executing-plans`.
- **You are on the change's branch**, never the default branch, with the change committed and a clean tree. Every task lands on this branch.
- **You may merge here.** Some harnesses block switching and merging in a folder other sessions share. Never work around that: open a private checkout with the tool the harness names (`ovnfs` in omp), on the change's branch, make it the change's checkout, and bring the commits back the way that tool does.
- **Workspace and ledger:** `bash SDD/scripts/sdd-workspace <plan>` prints the folder; the ledger is `progress.md` in it, with `# SDD ledger — plan: <plan>` as its first line and `Mode: tnkit-execute` as its second. Record every ruling there as `Ruling: <what> — <why> — <cost if wrong>`.
- **Conflict scan:** follow `SDD/references/preflight.md`. It matters more here: tasks that run together never see each other's work, so every name they share must be fixed in the plan first.

**Resuming?** The ticks in `tasks.md` say what landed. `git worktree list` and `git branch --list '<change>-task-*'` show what was under way. A finished one, with a DONE report in the workspace, goes to step 3. For an unfinished one, give a fresh implementer the same worktree. Every step ticked but no `Final review: clean` line in the ledger: go to section 4.

## 2. Start every ready task

`graph.py` prints `Ready`. Start all of those not already running, without waiting for a whole wave to finish. Two tasks whose tests need the same database, port or other single resource run one after the other.

For each task:

1. `git worktree add -b <change>-task-<N> <the change's checkout>/.superpowers/worktrees/<change>/task-<N> <the change's branch>`
2. `bash SDD/scripts/task-brief <plan> <N>` writes the brief and prints its path.
3. Dispatch a fresh implementer in the background with `SDD/implementer-prompt.md`, and the model that `SDD/SKILL.md` (Model Selection) advises. Give paths, not pasted content, and add to the prompt:
   - Work only in the worktree, given as an absolute path. Its branch already starts from the change's branch.
   - Read `test-driven-development` first, by the absolute path of `../test-driven-development/SKILL.md`: installed skills are not in git, so the worktree does not have them.
   - Set the worktree up as the project's instructions say. Report every test that was skipped or could not run there because it needs a file git does not track.
   - Do not edit `tasks.md`. The controller ticks it.
   - Before reporting DONE, merge the change's branch into the task's branch, resolve conflicts, and run the task's tests again.

When several tasks must first understand the same unfamiliar code, one read-only agent writes notes into the workspace once, and each prompt points to them.

## 3. Land each finished task

One at a time, as soon as it reports. For a status other than DONE, follow `SDD/references/handling-reports.md`; tasks that do not depend on it keep going.

1. On the change's branch: `git merge <change>-task-<N>`. On a conflict, `git merge --abort` and have the implementer merge the change's branch again. Do not resolve it yourself.
2. Run the task's verification here, with long output sent to a file in the workspace, and the tests its report lists as skipped. This is the first time the tasks meet. A failure goes to one implementer with `systematic-debugging`; nothing else lands until it passes.
3. Tick the task's steps in `tasks.md`, commit, and add to the ledger: `Task <N>: complete (commits <base7>..<head7>, tests: <command> → <result>)`.
4. `git worktree remove` its worktree and `git branch -d` its branch. If git refuses, look at what is left there before deciding; do not force it.
5. Go back to step 2: this task may have freed others.

Do not review the whole change before every task has landed: what is not built yet would read as missing.

Do not stop to ask between tasks. Stop only for the four reasons in `SDD/SKILL.md`: a destructive operation, a security-sensitive action, a side effect outside this repository, or a plan so broken that every way forward is a guess.

## 4. Review once

When every step is ticked, follow `SDD/references/final-review.md`: one review of the whole branch, one implementer for all its findings, one check of those fixes. "Reviewing code" in `AGENTS.md` says what to add to the reviewer's prompt. Then stop reviewing. Once the fixes are committed, add `Final review: clean at <full SHA of HEAD>` to the ledger. Keep the workspace; `tnkit-finish` still reads it.

Check that `git worktree list` shows no worktree of this change. Report what was built, the test results, the rulings and the deferred items. Then hand over to `tnkit-finish` as "Handing over" in `AGENTS.md` says.
