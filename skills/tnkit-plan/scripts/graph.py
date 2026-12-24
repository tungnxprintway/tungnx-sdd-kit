#!/usr/bin/env python3
"""Check the task graph of a plan and show which tasks can start now.

A task is done when every one of its steps is ticked. It is ready when it is not done and
every task it names in `**Blocked by:**` is.

Usage: graph.py openspec/changes/<change>/tasks.md
Exit: 0 usable, 1 problems in the plan, 2 usage.
"""

import re
import sys
from dataclasses import dataclass, field
from itertools import combinations
from pathlib import Path

ID = r"[A-Za-z0-9]+(?:\.[A-Za-z0-9]+)*"
TASK = re.compile(rf"^### Task ({ID})(?=[:\s]|$)")
BLOCKED = re.compile(r"^\*\*Blocked by:\*\*(.*)$")
STEP = re.compile(r"^- \[(.)\] ")
FILE = re.compile(r"^- (?:Create|Modify|Delete|Test):\s*(.+)$")
QUOTED = re.compile(r"(?:`[^`]+`(?:,\s*|\s+and\s+)?)+")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")


@dataclass
class Task:
    id: str
    blocked_by: str | None = None
    steps: list[str] = field(default_factory=list)
    files: set[str] = field(default_factory=set)
    blockers: set[str] = field(default_factory=set)  # direct
    before: set[str] = field(default_factory=set)  # direct and indirect
    wave: int = 1

    @property
    def done(self) -> bool:
        return bool(self.steps) and all(mark == "x" for mark in self.steps)


def paths(text: str) -> set[str]:
    """The paths of one `Files` bullet, without line ranges or the remark after them."""
    quoted = QUOTED.match(text)
    names = re.findall(r"`([^`]+)`", quoted.group()) if quoted else text.split()[:1]
    return {re.sub(r":\d+(?:-\d+)?$", "", name) for name in names}


def parse(text: str) -> list[Task]:
    tasks: list[Task] = []
    fence = ""
    for line in re.sub(r"<!--.*?-->", "", text, flags=re.S).splitlines():
        if mark := FENCE.match(line):
            if not fence:
                fence = mark.group(1)
            elif mark.group(1).startswith(fence) and not mark.group(2).strip():
                fence = ""
            continue
        if fence:
            continue
        if heading := TASK.match(line):
            tasks.append(Task(heading.group(1)))
        elif re.match(r"^#{1,3} ", line):
            tasks.append(Task(""))  # a closing section of the plan, not part of the task above it
        elif tasks:
            if blocked := BLOCKED.match(line):
                tasks[-1].blocked_by = blocked.group(1)
            elif step := STEP.match(line):
                tasks[-1].steps.append(step.group(1))
            elif file := FILE.match(line):
                tasks[-1].files |= paths(file.group(1))
    return [task for task in tasks if task.id]


def link(tasks: list[Task]) -> list[str]:
    """Fill in blockers and waves; return what is wrong with the plan."""
    problems = [] if tasks else ["no `### Task N:` heading"]
    names = {task.id for task in tasks}
    earlier: dict[str, Task] = {}
    for task in tasks:
        label = f"Task {task.id}"
        if task.id in earlier:
            problems.append(f"{label}: used by two tasks")
        if not task.steps:
            problems.append(f"{label}: has no steps")
        listed = re.sub(r"\([^)]*\)", "", task.blocked_by or "").strip(" .")
        if not listed:
            problems.append(f"{label}: no `**Blocked by:**` line; write `none` or the tasks")
        elif listed.lower() != "none":
            for item in listed.split(","):
                match = re.fullmatch(rf"Task ({ID})", item.strip())
                if not match:
                    problems.append(f"{label}: cannot read `{item.strip()}` in Blocked by; write `none` or `Task 1, Task 2`")
                elif match.group(1) not in names:
                    problems.append(f"{label}: blocked by Task {match.group(1)}, which is not in this plan")
                elif match.group(1) not in earlier:
                    problems.append(f"{label}: blocked by Task {match.group(1)}, which does not come before it")
                else:
                    task.blockers.add(match.group(1))
        task.before = task.blockers.union(*(earlier[i].before for i in task.blockers))
        task.wave = 1 + max((earlier[i].wave for i in task.blockers), default=0)
        earlier.setdefault(task.id, task)
    for one, two in combinations(tasks, 2):
        if one.id not in two.before and (shared := one.files & two.files):
            problems.append(
                f"Task {one.id} and Task {two.id} may run together but both touch {', '.join(sorted(shared))}: "
                f"add `Task {one.id}` to Blocked by of Task {two.id}, or cut them differently"
            )
    return problems


def listing(tasks: list[Task]) -> str:
    return ", ".join(f"Task {task.id}" + " ✓" * task.done for task in tasks) or "none"


def main() -> int:
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_file():
        print(__doc__, file=sys.stderr)
        return 2
    tasks = parse(Path(sys.argv[1]).read_text(encoding="utf-8"))
    if problems := link(tasks):
        print("\n".join(f"✗ {problem}" for problem in problems))
        return 1
    done = {task.id for task in tasks if task.done}
    waves = [[task for task in tasks if task.wave == n] for n in range(1, max(task.wave for task in tasks) + 1)]
    print(f"{len(tasks)} tasks, {len(done)} done")
    for number, wave in enumerate(waves, 1):
        print(f"  wave {number}: {listing(wave)}")
    print(f"Widest: {max(map(len, waves))}")
    print(f"Ready: {listing([task for task in tasks if not task.done and task.blockers <= done])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
