# Comments on a pull request

## Status and findings

```
[<role>] [<label>] <status-emoji> <status> · <round or short context>
Did: <one line>
✅ Done: <what passed or landed>
❌ Not done: <what failed or was skipped, and why>   (omit when nothing)
Next: <owner>
```

| Field | Values |
|---|---|
| role (who writes it) | `builder` · `qa` · `reviewer` · `orchestrator` |
| label | `blocker` · `issue` · `suggestion` · `nit` · `question` · `praise` · `report` |
| status emoji | ✅ pass, done · ❌ fail · ⏳ in progress · 🛑 blocked · 🙋 needs you · ↩️ moved back · ⚠️ warning |
| Next | `builder` · `qa` · `reviewer` · `you` · `none` |

- At most 8 lines of prose. Evidence before adjectives: the command, the commit, the `file:line`.
- Machine lines, such as `Local tests: <command>`, go last and do not count. Nor do screenshots, embedded as a table below.

```
[qa] [report] ❌ failing · round 1
Did: ran AC1–AC2, desktop + mobile
✅ Done: AC2 no request over 10 MB
❌ Not done: AC1 mobile: message under the keyboard
Next: builder
Local tests: npx playwright test e2e/upload-size.spec.ts
```

## Review threads

A comment on a line starts with the role that owns the fix, then the label:
`[builder] [blocker] uses new Date() — replace with clock.now()`.

A reply says `Fixed in <sha>`, or why the code stays as it is. Resolve a thread only after its reply.

## Reviewer report

ONE comment per PR, edited in place every round. Find it by its marker; post a new one only in the first round. Ids never change; a new finding takes the next free one.

```
<!-- tnkit:review-report -->
[reviewer] [report] ❌ bounced · round 2
Did: re-checked R1–R2
✅ Done: R1 fixed `src/cart.py:12`
❌ Not done: R2 not fixed `src/cart.py:31`
Next: builder

| ID | Owner | Class | Where | Finding | Status |
|---|---|---|---|---|---|
| R1 | builder | Bug | `src/cart.py:12` | average_price divides by zero on an empty cart | ✅ fixed |
| R2 | builder | Bug | `src/cart.py:31` | discount_pct not clamped to 0–100 | ❌ not fixed |
```

- Status words: `merge-ready` · `bounced` · `blocked` · `human-gated` · `unverified` · `merged`.
- Classes: Gap · Bug · Verification miss · Scope drift · Over-engineering.
- A later round starts from this table: check every open row against the code before anything new. A resolved thread or a reply is not evidence.

A review that ran before the PR was open has no comment to edit: its rounds are in the PR's Iteration history.

## Author notes

They explain each changed file in GitHub's **Files changed** view. The author posts them after opening the PR and refreshes them after each push. They are not findings, approval or proof that a test passed.

```markdown
**Purpose:** This file checks whether a code change may be merged.
**What changed:** It asks for fresh approval if the AI edits the code after approval.
**Why it matters:** Your earlier approval cannot allow code you have not reviewed.
```

- One note per changed file. Lockfiles, generated files and snapshots need none.
- One short sentence per label, in plain words. Say what the file does before its details: a test says what behavior it protects, a script when it runs, a config or document who follows the rule.
- Add a few notes on single lines where a reader needs the reason: a safety check, a choice that is hard to see, a changed behavior. Skip the obvious ones.
- NEVER put them into source files, and don't copy the PR body into them.

Write them from the PR's current diff into a JSON file outside the repository, then post them all at once. The script's path is relative to this skill's directory:

```json
[
  {"path": "src/gate.py", "purpose": "…", "changed": "…", "why": "…"},
  {"path": "src/gate.py", "line": 42, "key": "fresh-approval", "purpose": "…", "changed": "…", "why": "…"}
]
```

```bash
python3 scripts/writing.py notes <pr> <notes.json>
```

- `line` is a line of the new version inside the diff. `"side": "LEFT"` points at a removed line instead. `start_line` makes a range.
- `key` names a note on a line and stays the same on later runs.
- The script changes only its own earlier notes, leaves unchanged ones alone, never posts a second copy, and names the changed files that still have none.
