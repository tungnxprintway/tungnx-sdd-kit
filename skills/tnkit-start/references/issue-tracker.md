# Issue tracker: GitHub

What `wayfinder` and other skills mean by "the issue tracker". A project whose `AGENTS.md` names another tracker follows that instead.

`gh` finds the repository from the clone. Before the first issue of a session, check it with `gh repo view --json nameWithOwner`: in a fork, `gh` can point at the parent. Tickets that are work, not decisions, follow the format of `tnkit-writing`.

## Issues

| Need | Command |
|---|---|
| Read | `gh issue view <n> --json number,title,body,labels,comments` |
| Create | `gh issue create --title "…" --body-file <file>` |
| Comment | `gh issue comment <n> --body-file <file>` |
| Label | `gh issue edit <n> --add-label "…"` |
| Close | comment first, then `gh issue close <n>` |
| Child of an issue | `gh issue create --parent <n> …`, or `gh issue edit <n> --add-sub-issue <child>` |
| Blocked by | `gh issue create --blocked-by <n>,<n> …`, or `gh issue edit <child> --add-blocked-by <n>` |

The last two need `gh` 2.94 or newer. With an older one, write `Part of #<n>` or `Blocked by: #<n>` as the first line of the child's body.

## Wayfinding operations

- **Map:** one issue labelled `wayfinder:map`. Open maps: `gh issue list --label wayfinder:map`.
- **Ticket:** a child of the map labelled `wayfinder:research`, `wayfinder:prototype`, `wayfinder:grilling` or `wayfinder:task`. Create a missing label with `gh label create`.
- **Blocking:** as above. A ticket is free when every blocker is closed.
- **Frontier:** the map's open children without an assignee and without an open blocker. The first one is next:

  ```bash
  gh api --paginate 'repos/{owner}/{repo}/issues/<map>/sub_issues' --jq '.[] | select(.state == "open" and (.assignees | length) == 0 and .issue_dependencies_summary.blocked_by == 0) | "#\(.number) \(.title)"'
  ```

- **Claim:** `gh issue edit <n> --add-assignee @me`, before any other write.
- **Resolve:** comment the answer, close the ticket, then add its gist and link under `## Decisions so far` in the map's body.

Adapted from the GitHub tracker notes of [mattpocock/skills](https://github.com/mattpocock/skills) (MIT, © 2026 Matt Pocock).
