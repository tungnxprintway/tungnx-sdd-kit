### BMAD in this repository

BMAD's planning agents are installed here for large work that needs written documents others approve: `bmad-forge-idea`, `bmad-brainstorming`, `bmad-agent-analyst`, `bmad-agent-pm`, `bmad-agent-ux-designer`, `bmad-agent-architect`, `bmad-deep-recon`.

- One piece of work uses BMAD or `wayfinder`, NEVER both. The user chooses.
- `bmad-deep-recon` writes a cited report and checks its claims. Offer it instead of `research` when a wrong answer would be costly; run it only after the user agrees.
- They write only under `docs/planning/`, and never code. Commit those documents; `_bmad/` is generated.
- They stop at `status: final`. Hand each epic to `tnkit-plan`. BMAD's ticket, build and code-review agents are left out on purpose.
- `bmad-review` is for planning documents only. NEVER use it on code: "Reviewing code" above says how.
- A `DESIGN.md` or `PRODUCT.md` at the repository root is read-only input for them. UX work writes `EXPERIENCE.md` in its own run folder, and lists any token or component it needs changed as a proposal the user decides.
