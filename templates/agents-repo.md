## Spec-driven workflow

Installed by `sdd-kit`. A question, a lookup or a data check needs no workflow: answer it in chat, read only, with the evidence. For a feature, behavior change, bug or refactor, start with the `tnkit-start` skill. It recommends a workflow and the user chooses.

The backbone of every workflow is one OpenSpec change: `tnkit-plan` → `executing-plans` → `tnkit-finish`. No code before its plan exists.

| Workflow | Skills in order |
|---|---|
| Feature | `tnkit-plan` → user approves → `executing-plans` → `tnkit-finish` |
| Bug fix | `systematic-debugging` to the root cause → `tnkit-plan` → `executing-plans` → `tnkit-finish`. The user approves the plan when "correct" is debatable or the fix contradicts a spec |
| Small change: same behavior, same structure | `tnkit-plan` → `executing-plans` → `tnkit-finish`, no approval |
| Architecture improvement: same behavior, better structure | `improve-codebase-architecture` → user picks a candidate → `tnkit-plan` → user approves → `executing-plans` → `tnkit-finish` |
| Large work: large, unclear, or across repos | BMAD (PRD, UX when there is a screen, architecture) → the Feature workflow per epic |

Skills that join a workflow. Inside a workflow, when the condition holds, using the skill is required, not optional:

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

These rules override the installed skills:

- One plan per change: `openspec/changes/<change>/tasks.md`. Never `docs/superpowers/`.
- `superpowers:<name>` means the installed skill `<name>`. `using-git-worktrees` and `brainstorming` are left out on purpose: isolate work the way this project does (at least a feature branch), and settle intent in `tnkit-start`.
- Execute with `executing-plans`. Use `subagent-driven-development` only when the user asks or the plan is long and its tasks are independent; it costs far more.
- Tick a task's steps in `tasks.md` when its verification passes, in that task's commit.
- Finish through a pull request only. Never merge locally, commit to the default branch, or merge the PR.
- Run `ce-compound` only as `mode:non-interactive depth:lightweight`, from `tnkit-finish`. Never create `CONCEPTS.md`; terms go in the project's glossary.
- Before planning or debugging, search `docs/solutions/` for the area being changed.
- `validate-data` runs read only. Report what failed or could not be checked, and the caveats; give its full report only when the user asks. The project's metric definitions win over its examples.
- `wait-what` answers in the user's language: short, plain sentences and one concrete example. Its "Simplified Technical English" is about style, not about switching to English.

Each fact has one home: terms in the glossary, lasting decisions in ADRs, current behavior in `openspec/specs/`, plan and progress in the change, lessons in `docs/solutions/`.

`openspec/schemas/sdd/` and the installed skills belong to the kit: change them there, not here. After a fresh clone run `sdd-kit setup .`.
