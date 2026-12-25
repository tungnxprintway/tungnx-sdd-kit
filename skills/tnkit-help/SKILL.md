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
- When steps are ticked, the change's ledger: the `.superpowers/sdd/*/progress.md` whose first line names its `tasks.md`. `Mode:` is the execute skill it was started with, `Final review: clean at <SHA>` says the review is done.
- `gh pr view --json number,state,url` for the current branch. No PR is a normal answer.

## 2. Find the next step

| State | Next |
|---|---|
| Nothing started | `tnkit-start <work>` |
| A question, a lookup or a data check | `tnkit-start <question>`: answered directly, no workflow |
| The last answer was hard to follow | `wait-what` |
| Numbers to check before they are shared | `validate-data <query, report or numbers>` |
| Goal still has open questions, but one session can hold it | `grill-with-docs <idea>` |
| Work too big or too foggy for one session | `wayfinder <idea>` |
| A `wayfinder:map` issue is open, with open tickets | `wayfinder #<map>`: settles the next one |
| The map is clear, no change for a part | `tnkit-plan #<map> <part>` |
| A design question that needs something to look at or try | `prototype <question>` |
| A decision needs cited evidence from documentation, code or the web | `research <question>` |
| BMAD installed: documents being written | `bmad-agent-pm`, `bmad-agent-ux-designer`, `bmad-agent-architect` |
| BMAD installed: PRD final, no change for the epic | `tnkit-plan <path> E01` |
| Code hard to change or test, no single bug | `tnkit-start improve the architecture of <area>` |
| Root cause of a bug proven, no change yet | `tnkit-plan` |
| Change exists, no step ticked | The user reads `spec.md` and `tasks.md`, then names what to fix or runs the execute command |
| Some steps ticked, or all ticked but no clean final review in the ledger | The execute skill on the ledger's `Mode:` line, `executing-plans` when there is none. It resumes where it stopped, the final review included |
| Requirement changed midway | `openspec-update-change` |
| Every step ticked, final review clean, no PR | `tnkit-finish <change>` |
| A screen should be checked or judged on its own | `web-design-guidelines`, `impeccable critique` |
| PR open with review comments | `receiving-code-review` |
| PR open and green | The user reads its Risk block, then orders `tnkit-ship merge <pr>` |
| PR merged, not deployed | `tnkit-ship deploy <environment>`, when the project deploys by hand |
| PR merged, nothing to deploy | The first entry of `## Next changes` in its archived proposal, or the next part or epic: `tnkit-plan` |
| How to write a commit, PR, ticket or comment | `tnkit-writing` |

Before you say what a skill does or compare two skills, read their `SKILL.md`. This table only points.

When the next step is executing, run `python3 ../tnkit-plan/scripts/graph.py openspec/changes/<change>/tasks.md`, relative to this skill's directory, and give the command of the one that the table of execute skills in `AGENTS.md` picks.

## 3. Answer

In the user's language, at most a few lines:

1. Where the work stands, from what you saw.
2. The one thing to type or do next, in a code block.
3. Why, in one sentence. Name an alternative only when it is a real choice.

Write the command so that it also works in a new session, as "Handing over" in `AGENTS.md` says. Call a workflow by its name, never by a letter or number: Feature (Tính năng), Bug fix (Sửa bug), Small change (Việc nhỏ), Architecture improvement (Cải thiện kiến trúc), Large work (Việc lớn).
