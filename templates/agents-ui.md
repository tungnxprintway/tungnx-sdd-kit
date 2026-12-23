### Screens and interfaces

For work people see on a screen. One skill owns each stage:

| Stage | Skill | When |
|---|---|---|
| Design | `bmad-agent-ux-designer` | the screen belongs to a BMAD epic |
| | `impeccable shape` | a new or redesigned screen without a BMAD epic |
| Code | `shadcn`, `assistant-ui`, `primitives`, `runtime`, `update`, `vercel-react-best-practices` | those installed here, for the library being touched |
| Look | `playwright-cli` | before the work is called done |
| Check | `web-design-guidelines` | every changed screen |
| | `impeccable critique`, `impeccable audit` | a new screen or a large change |

- Never run both design skills for one screen. A small change to an existing screen needs neither.
- `DESIGN.md`, `PRODUCT.md` and theme tokens belong to the project. Change them only after the user agrees, even when a skill says to replace or regenerate them.
- `impeccable`: skill commands only. No `hooks on` and no `live` mode, which can start other agents without permission prompts.
- `playwright-cli` is for looking. Use the project's own Playwright when it has one, keep tests in the project's suite, and commit no browser state.
- When the app is not Next.js, skip the `server-*`, API route and hydration rules of `vercel-react-best-practices`, and read `next/dynamic` as `React.lazy` and SWR as the project's own data library.
- The project's own UI rules win over all of these.
