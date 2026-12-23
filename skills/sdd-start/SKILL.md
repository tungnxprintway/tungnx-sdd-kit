---
name: sdd-start
description: Use at the start of any request to build, change, fix or refactor something in this repository, before planning or editing. Settles intent and picks the route through OpenSpec, Superpowers and BMAD.
---

# Start work

Pick the smallest route that is safe, then hand over. Write no code here.

No `openspec/schemas/sdd/` in this repository means the workflow is not connected here. Say so, name `sdd-kit init .`, and do the task without this workflow.

## 1. Look before asking

- `openspec list` (changes in flight) and `openspec list --specs` (behavior already specified). Continue an existing change instead of opening a second one for the same work.
- Search `docs/solutions/` for the area. Read the matching lessons.
- Read the project's glossary and the ADRs that govern the area.

## 2. Pick the route

| Signal | Route |
|---|---|
| Several capabilities, unclear users or goal, or more than one repository | Planning folder: PRD and architecture with BMAD, then `sdd-plan` per epic |
| Observable behavior changes and the goal is clear | `sdd-plan` |
| Something is broken | `systematic-debugging`. If the fix changes specified behavior, or the spec is silent about it, `sdd-plan` before the fix |
| Behavior stays the same: refactor, docs, version bump | Implement, verify, `sdd-finish` |

Observable behavior is what a user or another system relies on: output, schema, metric value, API, schedule, exit code, permission.

Between two routes, take the smaller one and name what would move it to the larger one.

## 3. Settle intent

Ask only what the repository cannot answer and what would change the result: scope, a rule with two readings, a trade-off the user owns. Put the questions in one message, each with your recommended answer. No open question means no message.

## 4. Hand over

State the route and the reason in one or two sentences, then invoke the next skill. Do not wait for approval of the route itself.
