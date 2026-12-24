## Planning folder

Installed by `sdd-kit`. This folder holds product intent and architecture for the code repositories below. No code is written here.

{repos}

- Start with the `bmad` skill, or call one directly: `bmad-forge-idea` (test an idea), `bmad-brainstorming` (find ideas), `bmad-agent-analyst` (discovery), `bmad-agent-pm` (PRD), `bmad-agent-ux-designer` (screens and flows), `bmad-agent-architect` (architecture), `bmad-deep-recon` (cited research).
- Read the code repositories, their `AGENTS.md`, ADRs, glossary and `openspec/specs/` before asking what they already answer. Do not edit them from here.
- A code repository's `DESIGN.md` and `PRODUCT.md` are read-only input. UX work writes `EXPERIENCE.md` in its own run folder, and lists any token or component it needs changed as a proposal the user decides.
- Stop when the PRD, UX and architecture documents are `status: final` with no open `[ASSUMPTION]`. BMAD's ticket, build and code-review agents are left out on purpose.
- Hand off per epic: in the code repository, run `tnkit-plan` with the PRD path and the epic id. An epic that spans two repositories becomes one change in each.
- Keep ids (`E01`, `CAP-N`, `INV-N`, `FR-N`, `AD-N`) stable: changes in the code repositories cite them.
