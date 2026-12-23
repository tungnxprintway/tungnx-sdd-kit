---
name: sdd-start
description: Use at the start of any request to build, change, fix or refactor something in this repository, before planning or editing. Settles intent and picks the route through OpenSpec, Superpowers and BMAD.
---

# Start work

Pick the smallest route that is safe, then hand over. Write no code here.

No `openspec/schemas/sdd/` in this repository means the workflow is not connected here. Say so, name `sdd-kit install .`, and do the task without this workflow.

## 1. Look before asking

- `openspec list` (changes in flight) and `openspec list --specs` (behavior already specified). Continue an existing change instead of opening a second one for the same work.
- Search `docs/solutions/` for the area. Read the matching lessons.
- Read the project's glossary and the ADRs that govern the area.

## 2. Pick the route

| Signal | Route |
|---|---|
| Several capabilities, unclear users or goal, or more than one repository | BMAD, then `sdd-plan` per epic (see below) |
| Observable behavior changes and the goal is clear | `sdd-plan` |
| Broken, and the correct result is clear from a spec, test, document, earlier behavior or plain sense | `systematic-debugging` with a regression test, then `sdd-finish`. No change, no approval |
| Broken, but "correct" has more than one reading, or the fix contradicts a spec | `systematic-debugging` up to the root cause, then `sdd-plan` before the fix |
| Behavior stays the same: refactor, docs, version bump | Implement, verify, `sdd-finish` |

Observable behavior is what a user or another system relies on: output, schema, metric value, API, schedule, exit code, permission.

For the BMAD route, name the next skill for the user: `bmad-forge-idea` when the idea is untested, `bmad-agent-analyst` when users or goal are unclear, otherwise `bmad-agent-pm`; then `bmad-agent-ux-designer` when people will see a screen, and `bmad-agent-architect` when a lasting technical decision is open. When those skills are not installed here, they are in the separate planning folder: say so and stop.

Between two routes, take the smaller one and name what would move it to the larger one.

## 3. Settle intent

Ask only what the repository cannot answer and what would change the result: scope, a rule with two readings, a trade-off the user owns. Put the questions in one message, each with your recommended answer. No open question means no message.

## 4. Hand over

State the route and the reason in one or two sentences, then invoke the next skill. Do not wait for approval of the route itself.
