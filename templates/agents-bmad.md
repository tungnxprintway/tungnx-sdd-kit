### BMAD in this repository

BMAD's planning agents are installed here for large or unclear work: `bmad-forge-idea`, `bmad-brainstorming`, `bmad-agent-analyst`, `bmad-agent-pm`, `bmad-agent-ux-designer`, `bmad-agent-architect`, `bmad-deep-recon`.

- They write only under `docs/planning/`, and never code. Commit those documents; `_bmad/` is generated.
- They stop at `status: final`. Hand each epic to `tnkit-plan`. BMAD's ticket, build and code-review agents are left out on purpose.
- `bmad-review` is for planning documents only. Review code with `requesting-code-review`.
- A `DESIGN.md` or `PRODUCT.md` at the repository root is read-only input for them. UX work writes `EXPERIENCE.md` in its own run folder, and lists any token or component it needs changed as a proposal the user decides.
