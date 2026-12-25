---
name: tnkit-writing
description: The writing standard for commits, pull requests, tickets, PR comments and AGENTS.md sections. Use before writing or editing any of them, in every workflow and also outside one.
---

# Writing standard

One format for everything written into git and GitHub. This file has the rules, commits and pull requests. Read the reference only when you write one:

| Writing | Read |
|---|---|
| Issue or ticket | [references/tickets.md](references/tickets.md) |
| PR comment, review thread, reviewer report, author notes | [references/comments.md](references/comments.md) |

Write in the language the project's own documents use. Decision tickets of `wayfinder` keep the shape that skill gives them.

## Rules

- ALWAYS run prose through the `humanizer` skill when it is installed. Without it, use the plain-words rules at the end.
- ONE step per line. NEVER chain steps with arrows (`→`) in Problem, Context or Steps.
- EMBED screenshots, pinned to a commit: `![desktop](https://github.com/<owner>/<repo>/raw/<sha>/<path>)`. NEVER only link to them, NEVER upload to a public image host.
- NEVER write a "Not verified" or a "Next" section in a PR body. An unchecked acceptance criterion with its one-line reason replaces both.
- DON'T repeat the list of changed files. Author notes explain each file.
- DON'T restate the ticket. DON'T narrate ("I have successfully…").
- NEVER write a secret, a customer's name or a customer's data into any of these.

## 1 · Commit

```
<emoji> [<type>] <scope>: <subject>

- <short bullet>
- <short bullet>
Closes #<N>
Co-Authored-By: …
```

| Field | Rule | Required |
|---|---|---|
| Subject | `<emoji> [<type>] <scope>: <subject>` · imperative · at most 72 characters · scope in lower case | yes |
| Body | 1–4 short bullets: what changed, what proves it | yes, except trivial commits |
| `Closes #N` | when the commit finishes a ticket | when it applies |
| `--- decision ---` | a choice nothing written down settled: `question:`, `chose:` and why, on their own lines after the bullets | when it applies |
| `Co-Authored-By` | the model that helped write it | when an agent wrote it |

| Emoji | Type | Use for |
|---|---|---|
| ✨ | `feat` | new behavior |
| 🐛 | `fix` | bug fix |
| 🔧 | `chore` | tooling, config |
| ♻️ | `refactor` | same behavior, better shape |
| 🧪 | `test` | tests only |
| ⚡ | `perf` | faster, same behavior |
| 📝 | `docs` | docs only, specs and plans included |
| 👷 | `ci` | CI pipelines |
| 💄 | `ui` | visual polish, screenshots |
| 🔒 | `security` | auth, secrets, hardening |
| ⏪ | `revert` | revert a commit |
| 🚧 | `wip` | partial work, checkpoints |

```
🐛 [fix] receipts: show a size error over 10 MB

- 413 now shows "File too large"
- client checks size before upload
- e2e covers desktop + mobile
Closes #790
```

A project that merges by rebase keeps every commit, so every commit on the branch follows this. One that squashes takes the PR title as the subject, and the commits' bullets without duplicates plus `Closes #N` as the body.

Before a push, from the repository, with the script's path relative to this skill's directory:

```bash
python3 scripts/writing.py commits
```

It checks the subjects of the commits the default branch does not have yet. Reword a wrong one only while the branch is yours alone.

## 2 · Pull request

**Title:** the commit subject format. A prefix the project requires in PR titles, such as a task code, goes in front of it: `[IT-117] 🐛 [fix] receipts: show a size error over 10 MB`.

**Body:** these blocks, in this order.

| Block | Content | Required |
|---|---|---|
| Red check | a failing check it ships with, and why | when it applies |
| Status | one GitHub alert, one line. Rewritten on every push and at the merge | yes |
| `## Problem` | where, who, what happened | yes |
| `## Solution` | one bullet per change | yes |
| `## Acceptance criteria` | a checklist with a proof line under each | yes |
| Iteration history | a folded table, one row per round | yes |
| `## Before \| After` | screenshots side by side | when the screen changes |
| Decisions | folded: the rulings made while building, the deferred items, the lesson | when there are any |
| `## Risk` | level, door, blast radius | yes |

Edit one block at a time: read the body again right before you write it, and leave the other blocks as they are.

**Red check** comes first of all:

```
> [!WARNING]
> 🔴 Ships with a failing check: `e2e-mobile` · fails the same way on `main` since `5a2363b`
```

**Status:**

| State | Alert | Line |
|---|---|---|
| open | `> [!NOTE]` | ``⏳ In review · round 1 · ✅ 2/3 AC · Closes #790 · head `3f9c2a1` `` |
| merged | `> [!TIP]` | ``✅ Merged · `9c41e07` `` |
| blocked, red check | `> [!WARNING]` | `🛑 Blocked · needs you` |

A PR that does part of a ticket writes `Refs #N`, never `Closes #N`. A step only a person can do adds a line to the alert: ``> needs-you: `<command>` ``.

**Problem:** lettered steps, typed by hand because GitHub has no such list.

```
## Problem
- **Where:** Receipts page, `/dashboard/receipts`
  - a. Sign in
  - b. Click **Receipts** in the sidebar
  - c. Drag a 12 MB PDF onto **Drop receipts here**
- **Who:** any signed-in user
- **What happened:** the spinner never stops
```

A change without a screen names the job, command or table under Where. A refactor says what is hard today and for whom.

**Solution:** plain bullets, one change each. Name the OpenSpec change. Documentation you consulted goes last, as `Docs:` bullets.

**Acceptance criteria:** the scenarios of the spec, or what must stay true when no spec changes. Unchecked means not verified, and the proof line says why. A proof shows before and after where it can: the test that failed before the change and passes now, or the output that changed. Proof of a screen goes in Before | After.

```
## Acceptance criteria
- [x] 12 MB file shows the size message in 1 s\
  ↳ `e2e/upload-size.spec.ts:14` · failed on `5a2363b`, passes on `3f9c2a1`
- [ ] No new errors after the deploy\
  ↳ not verified: needs a production deploy · you
```

**Iteration history:**

```
<details><summary>Iteration history</summary>

| Lane | Done | Time | Details |
|---|---|---|---|
| 🔨 builder | ✅ | Oct 2, 10:02 +07 | 3 tasks · `3f9c2a1` |
| 🧐 reviewer | ❌ round 1 | Oct 2, 10:40 +07 | 2 Important |
| 🔨 builder | ✅ | Oct 2, 11:20 +07 | both fixed · `a81be07` |

</details>
```

Lanes: `🔨 builder`, `🔍 qa` (looked at the running screen), `🧐 reviewer`, `🔒 security`. Local time, from `date '+%b %-d, %H:%M %Z'`.

**Before | After:** one row per screen size, both commits in the header.

```
## Before | After
| | Before `5a2363b` | After `3f9c2a1` |
|---|---|---|
| Desktop | <img src="https://github.com/acme/app/raw/3f9c2a1/docs/ui/before-desktop.png" width="480"> | <img src="https://github.com/acme/app/raw/3f9c2a1/docs/ui/after-desktop.png" width="480"> |
```

The images have to be committed on the branch. Where the project keeps screenshots out of git, say in the proof line what was looked at instead.

**Risk:** NEVER left out. It is what the user reads before saying `merge`.

```
## Risk
🟢 **Low** · limit read from one constant; no plan differences.
- **Door:** two-way · revert the PR and the old check returns
- **Blast radius:** upload form · users with files over 10 MB see a new error
```

- Levels: 🟢 Low · 🟡 Medium · 🔴 High.
- **Door** is two-way when a revert undoes it, or one-way when it is hard to undo: a dropped or renamed column, rewritten data, a public API, a message that was sent. A one-way door is NEVER 🟢.
- **Blast radius** is a short label (`none`, `page`, `all users`, another repository) and one line on who breaks. When `blast-radius` ran, give the one fact the change is safe because of, and its proof.

## 3 · AGENTS.md section

Tables plus CAPS rules (NEVER / DON'T / ALWAYS). No prose paragraphs. At most 40 lines per section. `writing-for-agents` says what belongs there at all.

## Plain words, when `humanizer` is not installed

- Short sentences. One idea each.
- Plain words: "use", not "leverage"; "check", not "validate the integrity of".
- Cut filler: successfully, comprehensive, robust, seamless, essentially, in order to.
- Numbers over adjectives: "1.2 s", not "fast".
- Active voice: "the review found", not "it was found".
- No em-dash chains. No rhetorical questions. No closing summary line.

Adapted from the writing standard of [super-board](https://github.com/EricTechPro/super-board) (MIT, see LICENSE).
