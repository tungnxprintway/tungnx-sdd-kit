#!/usr/bin/env python3
"""Check commit subjects, and post the author notes of a pull request.

Usage:
  writing.py commits [<base>]          subjects of the commits HEAD has and <base> does not
                                       (default: the remote's default branch)
  writing.py notes <pr> <notes.json>   create or refresh one review comment per note
Exit: 0 fine, 1 something to fix, 2 usage.
"""

import json
import re
import subprocess
import sys
from pathlib import Path

TYPES = {
    "feat": "✨", "fix": "🐛", "chore": "🔧", "refactor": "♻️", "test": "🧪", "perf": "⚡",
    "docs": "📝", "ci": "👷", "ui": "💄", "security": "🔒", "revert": "⏪", "wip": "🚧",
}  # fmt: skip
SUBJECT = re.compile(r"^(\S+) \[([a-z]+)\] [a-z0-9][a-z0-9._/-]*: \S")
LONGEST = 72
MARKER = re.compile(r"<!-- tnkit:author-note v1 key=(\S+) -->")
FILE_KEY = "file-summary"


class Failed(Exception):
    pass


def run(*cmd: str, stdin: str | None = None) -> str:
    done = subprocess.run(cmd, input=stdin, text=True, capture_output=True)
    if done.returncode:
        raise Failed(f"{' '.join(cmd[:4])}: {(done.stderr or done.stdout).strip()}")
    return done.stdout


# --- commits ---------------------------------------------------------------------------


def subject_problem(subject: str) -> str:
    match = SUBJECT.match(subject)
    if not match:
        return "not `<emoji> [<type>] <scope>: <subject>`"
    emoji, kind = match.groups()
    if kind not in TYPES:
        return f"unknown type `{kind}`"
    # The emoji may come with or without its variation selector.
    if emoji.rstrip("\ufe0f") != TYPES[kind].rstrip("\ufe0f"):
        return f"`{kind}` goes with {TYPES[kind]}"
    return f"{len(subject)} characters, at most {LONGEST}" if len(subject) > LONGEST else ""


def commits(base: str) -> int:
    log = run("git", "log", "--no-merges", "--reverse", "--format=%h%x09%s", f"{base}..HEAD")
    subjects = [line.split("\t", 1) for line in log.splitlines()]
    problems = [(sha, subject, problem) for sha, subject in subjects if (problem := subject_problem(subject))]
    for sha, subject, problem in problems:
        print(f"✗ {sha} {subject}\n    {problem}")
    print(f"{len(subjects)} commits, {len(problems)} to reword")
    return 1 if problems else 0


# --- author notes ----------------------------------------------------------------------


def lines(path: str, query: str) -> list[dict]:
    return [json.loads(line) for line in run("gh", "api", "--paginate", path, "--jq", query).splitlines()]


def body_of(note: dict) -> str:
    return (
        f"<!-- tnkit:author-note v1 key={key_of(note)} -->\n"
        f"**Purpose:** {note['purpose']}\n**What changed:** {note['changed']}\n**Why it matters:** {note['why']}"
    )


def key_of(note: dict) -> str:
    return note.get("key", FILE_KEY)


def note_problems(notes: list[dict], changed: set[str]) -> list[str]:
    problems, seen = [], set()
    for note in notes:
        label = f"{note.get('path', '?')} {note.get('key', '')}".strip()
        if missing := [name for name in ("path", "purpose", "changed", "why") if not note.get(name)]:
            problems.append(f"{label}: missing {', '.join(missing)}")
            continue
        if note["path"] not in changed:
            problems.append(f"{label}: not a changed file of this PR")
        if ("line" in note) != (key_of(note) != FILE_KEY):
            problems.append(f"{label}: a note on a line needs its own `key`, and only such a note has one")
        if not re.fullmatch(r"\S+", key_of(note)):
            problems.append(f"{label}: `key` has a space")
        place = (note["path"], key_of(note))
        if place in seen:
            problems.append(f"{label}: given twice")
        seen.add(place)
    return problems


def payload(note: dict, head: str) -> dict:
    data = {"body": body_of(note), "path": note["path"], "commit_id": head}
    if "line" not in note:
        return data | {"subject_type": "file"}
    side = note.get("side", "RIGHT")
    data |= {"line": note["line"], "side": side}
    return data | ({"start_line": note["start_line"], "start_side": side} if "start_line" in note else {})


def notes(pr: str, file: Path) -> int:
    wanted = json.loads(file.read_text(encoding="utf-8"))
    pulls = "repos/{owner}/{repo}/pulls"
    head = json.loads(run("gh", "pr", "view", pr, "--json", "headRefOid"))["headRefOid"]
    changed = {f["filename"] for f in lines(f"{pulls}/{pr}/files", ".[] | {filename}")}
    if problems := note_problems(wanted, changed):
        print("\n".join(f"✗ {problem}" for problem in problems))
        return 1
    me = run("gh", "api", "user", "--jq", ".login").strip()
    mine = {
        (comment["path"], match.group(1)): comment
        for comment in lines(f"{pulls}/{pr}/comments", ".[] | {id, path, body, user: .user.login}")
        if comment["user"] == me and (match := MARKER.match(comment["body"]))
    }
    counts = {"new": 0, "changed": 0, "same": 0}
    for note in wanted:
        old = mine.get((note["path"], key_of(note)))
        if old and old["body"].replace("\r\n", "\n") == body_of(note):
            counts["same"] += 1
        elif old:
            data = json.dumps({"body": body_of(note)})
            run("gh", "api", "-X", "PATCH", f"{pulls}/comments/{old['id']}", "--input", "-", stdin=data)
            counts["changed"] += 1
        else:
            data = json.dumps(payload(note, head))
            run("gh", "api", "-X", "POST", f"{pulls}/{pr}/comments", "--input", "-", stdin=data)
            counts["new"] += 1
    print(", ".join(f"{count} {name}" for name, count in counts.items()))
    noted = {path for path, key in mine if key == FILE_KEY} | {n["path"] for n in wanted if "line" not in n}
    if left := sorted(changed - noted):
        print("No note yet:\n" + "\n".join(f"  {path}" for path in left))
    return 0


def main(args: list[str]) -> int:
    match args:
        case ["commits"]:
            return commits("origin/HEAD")
        case ["commits", base]:
            return commits(base)
        case ["notes", pr, file] if Path(file).is_file():
            return notes(pr, Path(file))
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Failed as error:
        print(f"✗ {error}")
        sys.exit(1)
