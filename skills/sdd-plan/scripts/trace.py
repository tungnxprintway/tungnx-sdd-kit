#!/usr/bin/env python3
"""Check that an OpenSpec change covers the source ids its proposal claims.

Usage: trace.py openspec/changes/<change>     (run from the repository root)
Exit: 0 covered or no source document, 1 gaps, 2 usage.
"""

import re
import sys
from pathlib import Path

ID = re.compile(r"\b(?:E\d{2,}|(?:CAP|INV|OKR|UJ|FR|REQ|BR|RULE|AD)-\d+)\b")
SOURCE = re.compile(r"^## Source[ \t]*\n(.*?)(?=^## |\Z)", re.S | re.M)
STATUS = re.compile(r"\A---\n.*?^status:[ \t]*[\"']?([\w-]+)", re.S | re.M)


def field(section: str, name: str) -> list[str]:
    return re.findall(rf"^- {name}:[ \t]*(.+?)[ \t]*$", section, re.M)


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
    finer = {i for i in claimed if "-" in i}
    problems += [f"{i}: not referenced in specs, design.md or tasks.md" for i in sorted(finer - covered)]

    known: set[str] = set()
    readable = 0
    for name in documents:
        path = root / name
        if not path.is_file():
            problems.append(f"{name}: source document not found")
            continue
        readable += 1
        text = path.read_text(encoding="utf-8")
        known |= set(ID.findall(text))
        status = STATUS.search(text)
        if status and status.group(1) != "final":
            problems.append(f"{name}: status is {status.group(1)}, not final")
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
        print("✓ every source id is covered")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
