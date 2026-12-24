---
name: tnkit-help
description: Use only when the user asks what to do next, where the current work stands, or which skill or workflow fits. Answers and stops; does not start the work. Any other question belongs to tnkit-start.
---

# Help

Answer the question and stop. Read only: edit nothing, run no workflow step, invoke no other skill.

## 1. See where the work stands

Skip this for a question about the skills themselves.

- `git status -sb` and the current branch.
- `openspec list`, then for the change in question `openspec instructions apply --change <name> --json`: `progress` counts the ticked steps.
- `gh pr view --json number,state,url` for the current branch. No PR is a normal answer.

## 2. Find the next step

| State | Next |
|---|---|
| Nothing started | `tnkit-start <work>` |
| A question, a lookup or a data check | `tnkit-start <question>`: answered directly, no workflow |
| The last answer was hard to follow | `wait-what` |
| Numbers to check before they are shared | `validate-data <query, report or numbers>` |
| Idea untested, or goal unclear | `bmad-forge-idea`, `bmad-brainstorming` or `bmad-agent-analyst` |
| A decision needs cited evidence from code, data, documents or the web | `bmad-deep-recon <question>` |
| PRD being written, or a screen not designed | `bmad-agent-pm`, `bmad-agent-ux-designer`, `bmad-agent-architect` |
| PRD final, no change for the epic | `tnkit-plan <path> E01` |
| Code hard to change or test, no single bug | `tnkit-start improve the architecture of <area>` |
| Root cause of a bug proven, no change yet | `tnkit-plan` |
| Change exists, not approved | The user reads `spec.md` and `tasks.md`, then approves or names what to fix |
| Approved, steps unticked | `executing-plans` |
| Requirement changed midway | `openspec-update-change` |
| Every step ticked, no PR | `tnkit-finish` |
| A screen should be checked or judged on its own | `web-design-guidelines`, `impeccable critique` |
| PR open with review comments | `receiving-code-review` |
| PR open and green | The user merges |

Before you say what a skill does or compare two skills, read their `SKILL.md`. This table only points.

`executing-plans` works in one session and is the default. `subagent-driven-development` uses a fresh agent per task: more careful, much more expensive, for long plans with independent tasks.

## 3. Answer

In the user's language, at most a few lines:

1. Where the work stands, from what you saw.
2. The one thing to type or do next, in a code block.
3. Why, in one sentence. Name an alternative only when it is a real choice.

Call a workflow by its name, never by a letter or number: Feature (Tính năng), Bug fix (Sửa bug), Small change (Việc nhỏ), Architecture improvement (Cải thiện kiến trúc), Large work (Việc lớn). Write commands the way the current agent accepts them: `/skill:<name>` in omp, `$<name>` in Codex, `/<name>` elsewhere.
