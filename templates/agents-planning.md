## Planning folder

Installed by `sdd-kit`. This folder holds product intent and architecture for the code repositories below. No code is written here.

{repos}

- Start with the `bmad` skill, or call an agent: `bmad-agent-analyst` (discovery), `bmad-agent-pm` (PRD), `bmad-agent-architect` (architecture).
- Read the code repositories, their `AGENTS.md`, ADRs, glossary and `openspec/specs/` before asking what they already answer. Do not edit them from here.
- Stop when the PRD and architecture are `status: final` with no open `[ASSUMPTION]`. BMAD's ticket, build and code-review agents are left out on purpose.
- Hand off per epic: in the code repository, run `sdd-plan` with the PRD path and the epic id. An epic that spans two repositories becomes one change in each.
- Keep ids (`E01`, `CAP-N`, `INV-N`, `FR-N`, `AD-N`) stable: changes in the code repositories cite them.
