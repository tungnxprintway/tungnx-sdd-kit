## Spec-driven workflow

Installed by `sdd-kit`. For a feature, behavior change, bug or refactor, start with the `sdd-start` skill. It picks the route.

| Work | Route |
|---|---|
| Large, unclear, or across repos | PRD and architecture in the planning folder (BMAD), then as below |
| Behavior change | `sdd-plan` → user approves → `executing-plans` → `sdd-finish` |
| Bug | `systematic-debugging` → `sdd-finish`; open a change only when the spec is wrong or silent |
| Refactor, docs, version bump | implement and verify → `sdd-finish`; no change |

These rules override the installed skills:

- One plan per change: `openspec/changes/<change>/tasks.md`. Never `docs/superpowers/`.
- `superpowers:<name>` means the installed skill `<name>`. `using-git-worktrees` and `brainstorming` are left out on purpose: isolate work the way this project does (at least a feature branch), and settle intent in `sdd-start`.
- Execute with `executing-plans`. Use `subagent-driven-development` only when the user asks or the plan is long and its tasks are independent; it costs far more.
- Tick a task's steps in `tasks.md` when its verification passes, in that task's commit.
- Finish through a pull request only. Never merge locally, commit to the default branch, or merge the PR.
- Run `ce-compound` only as `mode:non-interactive depth:lightweight`, from `sdd-finish`. Never create `CONCEPTS.md`; terms go in the project's glossary.
- Before planning or debugging, search `docs/solutions/` for the area being changed.

Each fact has one home: terms in the glossary, lasting decisions in ADRs, current behavior in `openspec/specs/`, plan and progress in the change, lessons in `docs/solutions/`.

`openspec/schemas/sdd/` and the installed skills belong to the kit: change them there, not here. After a fresh clone run `sdd-kit restore .`.
