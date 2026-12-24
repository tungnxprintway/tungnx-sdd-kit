#!/usr/bin/env python3
"""Check the source ids of an OpenSpec change against its BMAD documents.

Every id the proposal lists must reach the specs, design or plan, and every id the source
gives to the chosen epic must be listed as delivered or out of scope. Requirements the
source states without an id are invisible to this check.

Usage: trace.py openspec/changes/<change>     (run from the repository root)
Exit: 0 covered or no source document, 1 gaps, 2 usage.
"""

import re
import sys
from pathlib import Path

# Epic PRDs prefix their ids (E02-REQ-01); the prefix is part of the id.
ID = re.compile(r"\b(?:E\d{2,}-)?(?:CAP|INV|OKR|UJ|FR|REQ|BR|RULE|AD)-\d+\b|\bE\d{2,}\b")
EPIC = re.compile(r"E\d{2,}")
SOURCE = re.compile(r"^## Source[ \t]*\n(.*?)(?=^## |\Z)", re.S | re.M)
FRONTMATTER = re.compile(r"\A---\n(.*?)^---[ \t]*$", re.S | re.M)
COMMENT = re.compile(r"<!--.*?-->", re.S)


def field(section: str, name: str) -> list[str]:
    return re.findall(rf"^- {name}:[ \t]*(.+?)[ \t]*$", section, re.M)


def frontmatter(text: str, key: str) -> str:
    block = FRONTMATTER.search(text)
    value = re.search(rf"^{key}:[ \t]*[\"']?([\w-]+)", block.group(1), re.M) if block else None
    return value.group(1) if value else ""


def owed(text: str, epics: set[str]) -> set[str]:
    """Ids a document gives to the chosen epics."""
    if frontmatter(text, "template") == "prd-epic":
        requirements = {i for i in ID.findall(text) if re.search(r"(?:^|-)(?:REQ|FR)-", i)}
        return {i for i in requirements if not (e := EPIC.match(i)) or not epics or e.group() in epics}
    sections = re.findall(r"^### (E\d{2,})\b(.*?)(?=^#{1,3} |\Z)", text, re.S | re.M)
    return {i for epic, body in sections if epic in epics for i in ID.findall(body) if not EPIC.fullmatch(i)}


def trace(change: Path, root: Path) -> list[str]:
    proposal = (change / "proposal.md").read_text(encoding="utf-8")
    match = SOURCE.search(proposal)
    if not match:
        return []
    section = match.group(1)
    claimed = set(ID.findall(" ".join(field(section, "IDs"))))
    dropped = set(ID.findall(" ".join(field(section, "Out of scope"))))
    documents = field(section, "Document")

    problems = []
    if documents and not claimed:
        problems.append("Source names a document but lists no IDs")
    problems += [f"{i}: listed as delivered and as out of scope" for i in sorted(claimed & dropped)]

    # An epic id names the slice itself, so only finer ids must reappear in the change.
    artifacts = [*change.glob("specs/**/*.md"), change / "design.md", change / "tasks.md"]
    covered = set(ID.findall("\n".join(p.read_text(encoding="utf-8") for p in artifacts if p.is_file())))
    epics = {i for i in claimed if EPIC.fullmatch(i)}
    finer = claimed - epics
    problems += [f"{i}: not referenced in specs, design.md or tasks.md" for i in sorted(finer - covered)]

    known: set[str] = set()
    readable = 0
    for name in documents:
        path = root / name
        if not path.is_file():
            problems.append(f"{name}: source document not found")
            continue
        readable += 1
        text = COMMENT.sub("", path.read_text(encoding="utf-8"))
        known |= set(ID.findall(text))
        if (status := frontmatter(text, "status")) != "final":
            problems.append(f"{name}: status is {status or 'missing'}, not final")
        forgotten = owed(text, epics) - claimed - dropped
        problems += [f"{i}: in {name} for this epic, but neither delivered nor out of scope" for i in sorted(forgotten)]
    if documents and readable == len(documents):
        problems += [f"{i}: not found in the source documents" for i in sorted((claimed | dropped) - known)]
    return problems


def main() -> int:
    if len(sys.argv) != 2 or not (Path(sys.argv[1]) / "proposal.md").is_file():
        print(__doc__, file=sys.stderr)
        return 2
    problems = trace(Path(sys.argv[1]), Path.cwd())
    for problem in problems:
        print(f"✗ {problem}")
    if not problems:
        print("✓ every listed id is covered")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
