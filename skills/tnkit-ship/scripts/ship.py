#!/usr/bin/env python3
"""Prove a pull request on the newest base, then merge exactly what was proven.

Usage:
  ship.py prepare <pr>
      Refuse a PR that cannot be merged. When the base has moved, put the PR merged with the
      newest base into a throwaway checkout and print where.
  ship.py land <pr> --head <sha> --base <sha> [--method rebase|squash|merge]
      Merge, only while head and base are still the commits `prepare` printed.
  ship.py clean <pr>
      Remove the throwaway checkout.
Exit: 0 done, 1 refused, with the reason, 2 usage.
"""

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

FIELDS = "number,title,state,isDraft,headRefOid,baseRefName,reviewDecision"
METHODS = {"rebase": "rebaseMergeAllowed", "squash": "squashMergeAllowed", "merge": "mergeCommitAllowed"}


class Refused(Exception):
    pass


def run(*cmd: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    done = subprocess.run(cmd, text=True, capture_output=True)
    if check and done.returncode:
        raise Refused(f"{' '.join(cmd[:4])}: {(done.stderr or done.stdout).strip()}")
    return done


def git(*args: str) -> str:
    return run("git", *args).stdout.strip()


def mergeable(number: str) -> dict:
    """The PR as GitHub has it now, or the reason it must not be merged."""
    pr = json.loads(run("gh", "pr", "view", number, "--json", FIELDS).stdout)
    if pr["state"] != "OPEN":
        raise Refused(f"PR #{number} is {pr['state'].lower()}")
    if pr["isDraft"]:
        raise Refused(f"PR #{number} is a draft")
    if pr["reviewDecision"] == "CHANGES_REQUESTED":
        raise Refused(f"PR #{number} has a review that asks for changes")
    done = run("gh", "pr", "checks", number, "--json", "name,bucket", check=False)
    if done.stdout.strip():
        checks = json.loads(done.stdout)
    elif "no checks reported" in done.stderr:
        checks = []
    else:
        raise Refused(f"cannot read the checks of PR #{number}: {done.stderr.strip()}")
    for bucket, text in (("fail", "failed"), ("cancel", "was cancelled"), ("pending", "is still running")):
        if names := [check["name"] for check in checks if check["bucket"] == bucket]:
            raise Refused(f"check {text}: {', '.join(names)}")
    return pr | {"checks": len(checks)}


def newest_base(pr: dict) -> str:
    git("fetch", "--quiet", "origin", f"+refs/heads/{pr['baseRefName']}:refs/remotes/origin/{pr['baseRefName']}")
    return git("rev-parse", f"refs/remotes/origin/{pr['baseRefName']}")


def allowed_methods() -> list[str]:
    repo = json.loads(run("gh", "repo", "view", "--json", ",".join(METHODS.values())).stdout)
    return [name for name, field in METHODS.items() if repo[field]]


def folder(number: str) -> Path:
    # `.superpowers/` is git-ignored by the kit.
    return Path(git("rev-parse", "--show-toplevel")) / ".superpowers/worktrees" / f"pr-{number}"


def clean(number: str) -> None:
    """The checkout holds nothing but this script's merge and what the checks left behind."""
    if folder(number).exists():
        git("worktree", "remove", "--force", str(folder(number)))


def prepare(number: str) -> None:
    pr = mergeable(number)
    head, base = pr["headRefOid"], newest_base(pr)
    git("fetch", "--quiet", "origin", f"refs/pull/{number}/head")
    behind = git("rev-list", "--count", f"{head}..{base}")
    clean(number)
    print(f"PR:      #{number} {pr['title']}\nHead:    {head}\nBase:    {base} ({pr['baseRefName']})")
    print(f"Methods: {', '.join(allowed_methods())}\nChecks:  {pr['checks'] or 'none on GitHub'}\nBehind:  {behind}")
    if behind == "0":
        print("The head already contains the newest base: checks that ran on this head still hold.")
        return
    where = folder(number)
    where.parent.mkdir(parents=True, exist_ok=True)
    git("worktree", "add", "--quiet", "--detach", str(where), head)
    # A trial merge that is never pushed: no hooks, no signature.
    quiet = ["-c", "core.hooksPath=/dev/null", "-c", "user.name=ship", "-c", "user.email=ship@localhost"]
    merge = ["git", "-C", str(where), *quiet, "merge", "--quiet", "--no-edit", "--no-gpg-sign", base]
    if run(*merge, check=False).returncode:
        files = git("-C", str(where), "diff", "--name-only", "--diff-filter=U").split()
        clean(number)
        raise Refused(f"conflicts with the newest {pr['baseRefName']}: {', '.join(files) or 'see git merge'}")
    print(f"Folder:  {where}")


def land(number: str, head: str, base: str, method: str | None) -> None:
    pr, methods = mergeable(number), allowed_methods()
    if pr["headRefOid"] != head:
        raise Refused(f"the PR moved: checked {head[:8]}, head is now {pr['headRefOid'][:8]}. Prepare it again")
    if (now := newest_base(pr)) != base:
        raise Refused(f"{pr['baseRefName']} moved: checked on {base[:8]}, it is now {now[:8]}. Prepare it again")
    method = method or (methods[0] if len(methods) == 1 else None)
    if method not in methods:
        raise Refused(f"choose --method: this repository allows {', '.join(methods)}")
    title = ["--subject", pr["title"]] if method == "squash" else []
    merge = run("gh", "pr", "merge", number, f"--{method}", "--match-head-commit", head, *title, check=False)
    # GitHub's answer can get lost, and a merge queue answers before it merges: only the state counts.
    for attempt in range(5):
        after = json.loads(run("gh", "pr", "view", number, "--json", "state,mergeCommit").stdout)
        if after["state"] == "MERGED":
            break
        time.sleep(attempt)
    else:
        raise Refused(f"GitHub does not show PR #{number} as merged: {(merge.stderr or merge.stdout).strip()}")
    clean(number)
    print(f"Merged:  #{number} as {after['mergeCommit']['oid']}\n{pr['baseRefName']}: {newest_base(pr)}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("prepare", "land", "clean"):
        commands.add_parser(name).add_argument("pr", type=lambda text: str(int(text.lstrip("#"))))
    commands.choices["land"].add_argument("--head", required=True)
    commands.choices["land"].add_argument("--base", required=True)
    commands.choices["land"].add_argument("--method", choices=METHODS)
    args = parser.parse_args()
    try:
        if args.command == "prepare":
            prepare(args.pr)
        elif args.command == "land":
            land(args.pr, args.head, args.base, args.method)
        else:
            clean(args.pr)
    except Refused as error:
        print(f"✗ {error}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
