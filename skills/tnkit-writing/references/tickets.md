# Tickets

**Title:** `<emoji> [<kind>] <scope>: <what is wrong or wanted>` · at most 70 characters, no ticket number.

| Kind | Title tag |
|---|---|
| bug | `🐛 [bug]` |
| feature | `✨ [feat]` |
| ux | `💄 [ui]` |
| tests | `🧪 [test]` |
| docs | `📝 [docs]` |
| tech debt, refactor | `♻️ [refactor]` |
| security | `🔒 [security]` |

**Sections**, in this order:

| Section | Content | Required |
|---|---|---|
| `## Problem` | 1–3 sentences: what is wrong or missing, from the user's side | yes |
| `## Context` | `- **Where:**` with lettered steps, one per line; `- **Who:**`; the screenshot, embedded | yes · screenshot for a screen |
| `## Evidence` | the folded table below | bugs |
| `## Fix` | the intended change in 1–3 lines. No implementation plan | yes |
| `## Acceptance Criteria` | 2–5 `- [ ]` items, each checkable by a test | yes |
| `## Risk` | 🟢/🟡/🔴 level and one line | yes |
| `## Blocked by` | `- #N — why` bullets, or exactly `- None.` | yes |

A decision that is already made stays in Context, as a link to its spec or ADR.

```
🐛 [bug] receipts: spinner never stops over 10 MB

## Problem
A 12 MB PDF spins forever. The 413 is never handled.

## Context
- **Where:** `/dashboard/receipts`
  - a. Sign in as owner
  - b. Click **Receipts**
  - c. Drag `12mb.pdf` onto the drop zone
- **Who:** any signed-in user

## Fix
Map 413 to the size message; check size before upload.

## Acceptance Criteria
- [ ] Size message within 1 s of the drop
- [ ] No request over 10 MB leaves the browser

## Risk
🟢 **Low** · limit lives in two places today; the fix makes it one constant.

## Blocked by
- None.
```

## Evidence of a bug

Folded. All 12 rows, always; a missing one says `n/a — <why>`.

```
## Evidence
<details><summary>12 rows · 14 users</summary>

| Row | Value |
|---|---|
| Error + stack | `PayloadTooLargeError` · `app/api/receipts/route.ts:48` |
| Request / trace ID | `req_01JB8…7QK` |
| Error tracker | n/a — none in this project |
| Session replay | n/a — none in this project |
| Logs | `413 size=12.4MB` |
| Screenshots | ![desktop](https://github.com/acme/app/raw/5a2363b/docs/…/desktop.png) |
| Request or query + result | `POST /api/receipts/upload → 413` |
| Env + release | staging · `5a2363b` |
| First / last seen | Sep 28 · Oct 2 |
| Users or rows affected | 14 users (7 days) |
| Steps | 1. sign in 2. Receipts 3. drop `12mb.pdf` |
| Expected / actual | size message / endless spinner |

</details>
```

For wrong numbers, the query and its result are the evidence: give both, the source and how fresh it is.

## A mistake that came back

Same sections. Context names the boundary both cases share, the input that failed before, and what let it through. Evidence links each earlier PR or finding. One acceptance criterion replays the old failure: it fails on the old behavior for the reported reason, passes after the fix, and survives a refactor that keeps the behavior. An old failure that cannot be rebuilt stays unverified; an invented sample does not replace it.
