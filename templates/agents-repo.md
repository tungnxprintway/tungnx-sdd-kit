## Spec-driven workflow

Installed by `sdd-kit`. A question, a lookup or a data check needs no workflow: answer it in chat, read only, with the evidence. For a feature, behavior change, bug or refactor, start with the `tnkit-start` skill. It recommends a workflow and the user chooses.

The backbone of every workflow is one OpenSpec change: `tnkit-plan` → execute → `tnkit-finish`. No code before its plan exists.

| Workflow | Skills in order |
|---|---|
| Feature | `tnkit-plan` → user approves → execute → `tnkit-finish` |
| Bug fix | `systematic-debugging` to the root cause → `tnkit-plan` → execute → `tnkit-finish`. The user approves the plan when "correct" is debatable or the fix contradicts a spec |
| Small change: same behavior, same structure | `tnkit-plan` → execute → `tnkit-finish`, no approval |
| Architecture improvement: same behavior, better structure | `improve-codebase-architecture` → user picks a candidate → `tnkit-plan` → user approves → execute → `tnkit-finish` |
| Large work: large, unclear, or across repos | BMAD (PRD, UX when there is a screen, architecture) → the Feature workflow per epic |

Execute means one of three skills. The user chooses; without a choice it is `executing-plans`:

| Skill | How | Recommend it when |
|---|---|---|
| `executing-plans` | One agent does every task in one session, one review at the end. Cheapest | The plan is short, or its tasks build closely on each other |
| `subagent-driven-development` | A fresh agent and a review per task, one task at a time. Most careful, most expensive | The plan is too long for one session's context and is mostly a chain, or a mistake would be costly |
| `tnkit-execute` | Independent tasks at the same time, each in its own worktree, one review at the end. Fastest on a wide plan | The plan is too long for one session's context and `graph.py` of `tnkit-plan` shows `Widest` 3 or more |

### Handing over

A step ends when its result is ready and the next skill in the workflow takes over: the workflow is proposed, the root cause is proven, a candidate is picked, the plan is ready, the plan is executed, the PR is open. End that message with:

1. What is done and where it is: the change, the branch, the PR.
2. An offer to go on here, and the short answer that starts it.
3. The command for the next step in a code block, to type here or paste into a new session: the skill, the change's name, and a few words. For executing, give all three commands, the recommended one first, each with a reason from this plan in one line, and say when one gains nothing here.

Then stop and wait. Go on without stopping only when the user asked for the whole run, when nobody can answer, or in a Small change or a Bug fix whose plan needs no approval; those hand over once, when the PR is open.

- A new session knows only the repository. Commit the work on the feature branch first, and put into the command whatever exists only in this conversation, such as the root cause or a decision.
- When the work is in a worktree or another separate checkout, give its path and say that the new session must be opened there.
- An execute command that names a change approves its plan as it is in the repository.
- Write commands the way the current agent accepts them: `/skill:<name>` in omp, `$<name>` in Codex, `/<name>` elsewhere.

### Skills that join a workflow

Inside a workflow, when the condition holds, using the skill is required, not optional:

| Condition | Skill |
|---|---|
| Behavior is added, changed or fixed | `test-driven-development`: a failing test first. When behavior stays the same, the existing tests must pass before and after |
| A test or a step fails for an unknown reason, in any workflow | `systematic-debugging` |
| A module's interface or seam is designed or moved | `codebase-design` |
| A glossary term or an ADR is added or changed | `domain-modeling`, in the project's own format |
| A query, metric or report is added or changed, and its numbers will be used | `validate-data` |
| A skill, `AGENTS.md` or `CLAUDE.md` is written or changed | `writing-for-agents` |
| The user wants a plan or an idea challenged | `grilling` |
| A requirement changes after the plan | `openspec-update-change` |
| Review comments arrive | `receiving-code-review` |
| Before saying anything is done, fixed or passing | `verification-before-completion` |
| People see the change on a screen | the UI skills below, when installed |

`bmad-deep-recon` writes a cited report and a claims file. Offer it when a question or a decision needs evidence from many sources; run it only after the user agrees.

### Rules

These override the installed skills:

- One plan per change: `openspec/changes/<change>/tasks.md`. Never `docs/superpowers/`.
- `superpowers:<name>` means the installed skill `<name>`. `using-git-worktrees` and `brainstorming` are left out on purpose: isolate work the way this project does (at least a feature branch), and settle intent in `tnkit-start`.
- Tick a task's steps in `tasks.md` when its verification passes, in that task's commit. In `tnkit-execute` only the controller ticks, after the merge.
- The ledger, `progress.md` in the plan's folder under `.superpowers/sdd/`, tells a later session where an execution stands. Its second line is `Mode: <the execute skill>`. When the final review is clean and its fixes are committed, add `Final review: clean at <full SHA of HEAD>`. Ticked steps alone do not mean the change was reviewed.
- After executing, hand over to `tnkit-finish`, not `finishing-a-development-branch`. Keep the plan's folder under `.superpowers/sdd/`: its ledger holds the rulings and deferred items, and `tnkit-finish` deletes it.
- Finish through a pull request only. Never commit to or merge into the default branch, and never merge the PR. Task branches of `tnkit-execute` merge into the change's branch.
- Run `ce-compound` only as `mode:non-interactive depth:lightweight`, from `tnkit-finish`. Never create `CONCEPTS.md`; terms go in the project's glossary.
- Before planning or debugging, search `docs/solutions/` for the area being changed.
- `validate-data` runs read only. Report what failed or could not be checked, and the caveats; give its full report only when the user asks. The project's metric definitions win over its examples.
- `wait-what` answers in the user's language: short, plain sentences and one concrete example. Its "Simplified Technical English" is about style, not about switching to English.

Each fact has one home: terms in the glossary, lasting decisions in ADRs, current behavior in `openspec/specs/`, plan and progress in the change, lessons in `docs/solutions/`.

`openspec/schemas/sdd/` and the installed skills belong to the kit: change them there, not here. After a fresh clone run `sdd-kit setup .`.
