---
name: tnkit-start
description: Use at the start of any request to build, change, fix, refactor or restructure something in this repository, before planning or editing. Settles intent and has the user choose the workflow. Also takes questions, lookups and data checks, and answers them directly without a workflow.
---

# Start work

Answer what only needs an answer. For everything else, recommend the smallest workflow that is safe, let the user choose, then hand over. Write no code here.

## 1. Does this need a workflow?

A request that changes nothing in the repository needs none: a question, an explanation, a lookup, a data check, reading logs, an opinion on code. Do it now, answer in chat, and skip the rest of this skill.

- **Read only.** No file edits, no branch, no OpenSpec change, no writes to a database or service. Keep queries bounded, and run them where the project's instructions allow.
- **Show the evidence.** For data: the query, the source, and how fresh it is. For code: `path:line`. Say what you could not check. Numbers the user will report or decide on go through `validate-data` first.
- **Something is wrong?** Look for the cause with the read-only steps of `systematic-debugging`, report it, and offer the Bug fix workflow. Do not fix it.
- **Too broad for one answer?** Answer what you can, then offer a cited report with `research`. It writes a file, so run it only after the user agrees.

An operation the user orders needs no workflow either. A merge or a deploy goes to `tnkit-ship`; anything else, such as rerunning a job, follows the project's runbook and its confirmation rules.

When it is unclear whether the user wants an answer or a change, answer first and offer the change. A request with both gets its answer first, then the workflow for the change.

## 2. Look before asking

No `openspec/schemas/sdd/` in this repository means the kit is not connected here. Say so, name `sdd-kit setup .`, and do the task without a workflow.

- `openspec list` (changes in flight) and `openspec list --specs` (behavior already specified). Continue an existing change instead of opening a second one for the same work.
- Search `docs/solutions/` for the area. Read the matching lessons.
- Read the project's glossary and the ADRs that govern the area.

## 3. Find the workflow to recommend

Every workflow has the same backbone: `tnkit-plan` → execute → `tnkit-finish`, on one OpenSpec change. They differ in what comes before the plan and in who approves it. The way to execute is chosen when the plan is ready, not here.

| Workflow | In Vietnamese | Signal | Before the plan | Plan approval |
|---|---|---|---|---|
| **Feature** | Tính năng | Observable behavior changes and one session can hold it | `grilling` with `domain-modeling`, when the goal still has open questions | Yes |
| **Bug fix** | Sửa bug | Something is broken | `systematic-debugging`, up to the root cause | Only when "correct" has more than one reading, or the fix contradicts a spec |
| **Small change** | Việc nhỏ | Behavior stays the same and the structure stays: rename, docs, version bump, local cleanup | | No |
| **Architecture improvement** | Cải thiện kiến trúc | Behavior stays the same but the structure is the problem: hard to change, hard to test, one concept spread over many modules | `improve-codebase-architecture` (section 6) | Yes |
| **Large work** | Việc lớn | Too big or too foggy for one session: several capabilities, decisions that wait on each other, or more than one repository | `wayfinder` (section 7), then one plan per part | Yes, per part |

Observable behavior is what a user or another system relies on: output, schema, metric value, API, schedule, exit code, permission.

Then add every other skill this request needs. "Skills that join a workflow" in `AGENTS.md` lists them with their conditions; a condition that holds makes the skill part of the workflow, not an option. When the choice itself needs evidence from several sources first, offer `research`, and come back to this section with its report.

Between two workflows, take the smaller one and name what would move it to the larger one.

## 4. Let the user choose

Send one message, with the agent's question tool when it has one, then wait for the answer:

- **Workflow.** The recommended one first, marked as recommended, with the reason from this request in one sentence. Then at most two others, and only those whose signal also matches this request. Never offer Small change when observable behavior changes. When only one fits, offer that one and ask for a yes. For each: its skills in order, the joining ones included, and whether the plan must be approved before code.
- **The command** that starts the recommended workflow, as "Handing over" in `AGENTS.md` says: its first skill, the request in a few words, and the workflow's name.
- **Open questions**, only what the repository cannot answer and what would change the result: scope, a rule with two readings, a trade-off the user owns. Each with your recommended answer. Often there are none.

Call a workflow by its name, never by a letter or number. To a user who writes Vietnamese, use the Vietnamese name from the table.

Ask for the workflow even when it looks obvious. Skip it only when:

- the user already named the workflow or its first skill in this request;
- the work continues an existing change: its workflow is settled;
- nobody can answer, as in a headless run: take the recommended one and say so.

When the user picks one you did not recommend, name the risk once, then follow it.

## 5. Hand over

Once the user has chosen, invoke the first skill of the workflow. Whatever comes before the plan ends in `tnkit-plan`, never in code: `systematic-debugging` stops at the proven root cause, and its fix is planned and executed like any other change.

Ask about the workflow again only when a finding makes it wrong, such as a small change that turns out to alter behavior.

## 6. Architecture improvement

`improve-codebase-architecture` cannot be invoked by an agent. Read `../improve-codebase-architecture/SKILL.md`, relative to this skill's directory, and follow it with these differences:

- Its HTML report shows repository content: set Mermaid to `securityLevel: "strict"`, not `"loose"`.
- The user picks one candidate. It becomes one change; name the others in the hand-over, do not plan them.
- Be on a feature branch before `domain-modeling` edits a glossary or an ADR. Use the project's own glossary and ADR locations and format when it has them.
- When the grilling ends, hand `tnkit-plan` the candidate and the decisions. Do not refactor from the conversation.

Without that file, say so, name `sdd-kit setup .`, and stop.

## 7. Large work

`wayfinder` turns the work into a map of decisions on the issue tracker and settles them one at a time. It makes decisions, not code. An agent cannot invoke it: give the user the command, and stop.

- **A map for this work is already open?** `gh issue list --label wayfinder:map` shows it. Give the command with its number, so that the next open decision gets settled: `wayfinder #476`.
- **No map yet:** `wayfinder <the idea in one or two sentences>`.
- **The way is clear**, no open ticket and nothing left under "Not yet specified": hand each part to `tnkit-plan` with the map's number and the part's name. One plan per part and per repository.

When `bmad-*` skills are installed here, BMAD is the other way: for work whose PRD or architecture other people must read and approve. Let the user choose one of the two. The order there is `bmad-forge-idea` when the idea is untested, `bmad-agent-analyst` when users or goal are unclear, otherwise `bmad-agent-pm`; then `bmad-agent-ux-designer` when people will see a screen, and `bmad-agent-architect` when a lasting technical decision is open. Not installed and the user wants it: `sdd-kit setup . --bmad`.
