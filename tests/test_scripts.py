"""Offline tests of the scripts that merge a PR and write its notes: real git, a stand-in for `gh`."""

import contextlib
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from importlib.machinery import SourceFileLoader
from pathlib import Path
from unittest import mock

KIT = Path(__file__).resolve().parent.parent


def load(name: str, path: Path):
    spec = importlib.util.spec_from_loader(name, SourceFileLoader(name, str(path)))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ship = load("ship", KIT / "skills/tnkit-ship/scripts/ship.py")
writing = load("writing", KIT / "skills/tnkit-writing/scripts/writing.py")

# Answers from gh.json beside it, and writes every change it is asked for back into that file.
FAKE_GH = """#!{python}
import json, sys
from pathlib import Path
file = Path(__file__).with_name("gh.json")
state, args = json.loads(file.read_text()), sys.argv[1:]
def save():
    file.write_text(json.dumps(state))
if args[:2] == ["pr", "view"]:
    print(json.dumps(state["pr"]))
elif args[:2] == ["pr", "checks"]:
    if not state["checks"]:
        sys.exit("no checks reported on the 'x' branch")
    print(json.dumps(state["checks"]))
    sys.exit(0 if all(c["bucket"] == "pass" for c in state["checks"]) else 8)
elif args[:2] == ["repo", "view"]:
    print(json.dumps(state["repo"]))
elif args[:2] == ["pr", "merge"]:
    state["merged_with"] = args[2:]
    if state["merge"] != "refused":
        state["pr"] |= {{"state": "MERGED", "mergeCommit": {{"oid": "f" * 40}}}}
    save()
    sys.exit(0 if state["merge"] == "works" else "HTTP 502")
elif args[0] == "api":
    path = next(a for a in args[1:] if a == "user" or a.startswith("repos/"))
    if path == "user":
        print("me")
    elif "POST" in args:
        note = json.load(sys.stdin)
        state["comments"].append(note | {{"id": len(state["comments"]) + 1, "user": "me"}})
        state["writes"] += 1
        save()
    elif "PATCH" in args:
        comment = next(c for c in state["comments"] if str(c["id"]) == path.rsplit("/", 1)[1])
        comment |= json.load(sys.stdin)
        state["writes"] += 1
        save()
    elif path.endswith("/files"):
        sys.stdout.writelines(json.dumps({{"filename": f}}) + "\\n" for f in state["files"])
    else:
        sys.stdout.writelines(json.dumps(c) + "\\n" for c in state["comments"])
"""


class WithGitHub(unittest.TestCase):
    """A clone of a bare `origin`, with pull request 1 changing pr.txt on top of the first commit."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        (self.tmp / "bin").mkdir()
        (self.tmp / "bin/gh").write_text(FAKE_GH.format(python=sys.executable))
        (self.tmp / "bin/gh").chmod(0o755)
        who = {f"GIT_{role}_{part}": "t@t" for role in ("AUTHOR", "COMMITTER") for part in ("NAME", "EMAIL")}
        env = mock.patch.dict(os.environ, who | {"PATH": f"{self.tmp}/bin:{os.environ['PATH']}", "HOME": tmp.name})
        env.start()
        self.addCleanup(env.stop)
        self.repo = self.tmp / "repo"
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(self.tmp / "origin.git")], check=True)
        subprocess.run(["git", "clone", "-q", str(self.tmp / "origin.git"), str(self.repo)], check=True, capture_output=True)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.repo)
        self.git("checkout", "-q", "-B", "main")
        self.commit("a.txt", "one\n")
        self.git("push", "-q", "origin", "main")
        self.git("remote", "set-head", "origin", "main")
        self.git("checkout", "-q", "-b", "feat/x")
        self.head = self.commit("pr.txt", "pr\n")
        self.git("push", "-q", "origin", "HEAD:refs/pull/1/head")
        self.gh(
            pr={"number": 1, "title": "✨ [feat] x: y", "state": "OPEN", "isDraft": False, "headRefOid": self.head,
                "baseRefName": "main", "reviewDecision": ""},
            checks=[{"name": "ci", "bucket": "pass"}],
            repo={"rebaseMergeAllowed": True, "squashMergeAllowed": False, "mergeCommitAllowed": False},
            merge="works", files=["a.py", "b.py"], comments=[], writes=0,
        )  # fmt: skip

    def git(self, *args):
        return subprocess.run(["git", *args], check=True, text=True, capture_output=True).stdout.strip()

    def commit(self, name, text, message="🔧 [chore] x: y"):
        Path(name).write_text(text)
        self.git("add", "-A")
        self.git("commit", "-qm", message)
        return self.git("rev-parse", "HEAD")

    def move_main(self, name, text):
        """Another pull request landed."""
        self.git("checkout", "-q", "main")
        sha = self.commit(name, text)
        self.git("push", "-q", "origin", "main")
        self.git("checkout", "-q", "feat/x")
        return sha

    def gh(self, **changes):
        file = self.tmp / "bin/gh.json"
        state = json.loads(file.read_text()) if file.exists() else {}
        file.write_text(json.dumps(state | changes))
        return state | changes

    def call(self, module, *args):
        out = io.StringIO()
        with mock.patch.object(sys, "argv", ["x", *args]), contextlib.redirect_stdout(out), mock.patch("time.sleep"):
            code = module.main() if module is ship else module.main(list(args))
        return code, out.getvalue()


class Ship(WithGitHub):
    where = Path(".superpowers/worktrees/pr-1")

    def test_a_moved_base_is_tried_together_with_the_pr_and_then_merged(self):
        base = self.move_main("b.txt", "two\n")
        branch, tip = self.git("branch", "--show-current"), self.git("rev-parse", "HEAD")
        code, out = self.call(ship, "prepare", "#1")
        self.assertEqual(code, 0, out)
        self.assertIn(f"Head:    {self.head}\nBase:    {base} (main)", out)
        self.assertIn("Behind:  1\n", out)
        self.assertEqual({p.name for p in self.where.glob("*.txt")}, {"a.txt", "b.txt", "pr.txt"})
        # What the checks leave behind does not stop the merge.
        (self.where / "report.xml").write_text("x")
        code, out = self.call(ship, "land", "1", "--head", self.head, "--base", base)
        self.assertEqual(code, 0, out)
        self.assertIn(f"Merged:  #1 as {'f' * 40}\nmain: {base}", out)
        self.assertEqual(self.gh()["merged_with"], ["1", "--rebase", "--match-head-commit", self.head])
        self.assertFalse(self.where.exists())
        self.assertEqual((self.git("branch", "--show-current"), self.git("rev-parse", "HEAD")), (branch, tip))

    def test_a_head_that_has_the_newest_base_needs_no_folder(self):
        code, out = self.call(ship, "prepare", "1")
        self.assertEqual(code, 0)
        self.assertIn("Behind:  0\n", out)
        self.assertFalse(self.where.exists())

    def test_a_conflict_is_refused_and_leaves_nothing(self):
        self.move_main("pr.txt", "other\n")
        code, out = self.call(ship, "prepare", "1")
        self.assertEqual(code, 1)
        self.assertIn("conflicts with the newest main: pr.txt", out)
        self.assertFalse(self.where.exists())
        self.assertEqual(len(self.git("worktree", "list").splitlines()), 1)

    def test_nothing_lands_once_head_or_base_moved(self):
        base = self.git("rev-parse", "origin/main")
        self.move_main("b.txt", "two\n")
        code, out = self.call(ship, "land", "1", "--head", self.head, "--base", base)
        self.assertEqual(code, 1)
        self.assertIn("main moved", out)
        now = self.git("rev-parse", "origin/main")
        code, out = self.call(ship, "land", "1", "--head", base, "--base", now)
        self.assertEqual(code, 1)
        self.assertIn("the PR moved", out)
        self.assertNotIn("merged_with", self.gh())

    def test_a_pr_that_is_not_ready_is_refused_by_both_steps(self):
        pr, base = self.gh()["pr"], self.git("rev-parse", "origin/main")
        for change, message in (
            ({"pr": pr | {"state": "CLOSED"}}, "is closed"),
            ({"pr": pr | {"isDraft": True}}, "is a draft"),
            ({"pr": pr | {"reviewDecision": "CHANGES_REQUESTED"}}, "asks for changes"),
            ({"checks": [{"name": "ci", "bucket": "fail"}]}, "check failed: ci"),
            ({"checks": [{"name": "ci", "bucket": "pending"}]}, "check is still running: ci"),
        ):
            for args in (["prepare", "1"], ["land", "1", "--head", self.head, "--base", base]):
                with self.subTest(message, step=args[0]):
                    before = self.gh()
                    self.gh(**change)
                    code, out = self.call(ship, *args)
                    self.assertEqual(code, 1)
                    self.assertIn(message, out)
                    self.assertNotIn("merged_with", self.gh())
                    self.gh(**before)

    def test_a_repository_without_checks_can_merge(self):
        self.gh(checks=[])
        code, out = self.call(ship, "prepare", "1")
        self.assertEqual(code, 0)
        self.assertIn("Checks:  none on GitHub", out)

    def test_several_allowed_methods_need_a_choice(self):
        self.gh(repo={"rebaseMergeAllowed": True, "squashMergeAllowed": True, "mergeCommitAllowed": False})
        land = ["land", "1", "--head", self.head, "--base", self.git("rev-parse", "origin/main")]
        code, out = self.call(ship, *land)
        self.assertEqual(code, 1)
        self.assertIn("allows rebase, squash", out)
        self.assertEqual(self.call(ship, *land, "--method", "merge")[0], 1)
        self.assertEqual(self.call(ship, *land, "--method", "squash")[0], 0)
        self.assertIn("--squash", self.gh()["merged_with"])
        self.assertIn("✨ [feat] x: y", self.gh()["merged_with"])

    def test_only_the_state_on_github_says_merged(self):
        land = ["land", "1", "--head", self.head, "--base", self.git("rev-parse", "origin/main")]
        self.gh(merge="refused")
        code, out = self.call(ship, *land)
        self.assertEqual(code, 1)
        self.assertIn("does not show PR #1 as merged: HTTP 502", out)
        self.gh(merge="answer lost")
        self.assertEqual(self.call(ship, *land)[0], 0)


class Subjects(unittest.TestCase):
    def test_the_standard_format_passes(self):
        for subject in (
            "🐛 [fix] receipts: show a size error over 10 MB",
            "♻️ [refactor] web/cards: one module keeps a card",
            "♻ [refactor] web: the emoji without its variation selector",
        ):
            self.assertEqual(writing.subject_problem(subject), "", subject)

    def test_anything_else_is_named(self):
        for subject, problem in (
            ("fix(receipts): show a size error", "not `<emoji>"),
            ("🐛 [fix] show a size error", "not `<emoji>"),
            ("🐛 [fix] Receipts: show a size error", "not `<emoji>"),
            ("🐛 [bug] receipts: show a size error", "unknown type `bug`"),
            ("✨ [fix] receipts: show a size error", "`fix` goes with 🐛"),
            ("🐛 [fix] receipts: " + "x" * 60, "at most 72"),
        ):
            self.assertIn(problem, writing.subject_problem(subject), subject)

    def test_the_table_and_the_check_agree(self):
        rules = (KIT / "templates/agents-repo.md").read_text()
        standard = (KIT / "skills/tnkit-writing/SKILL.md").read_text()
        for kind, emoji in writing.TYPES.items():
            self.assertIn(f"{emoji} `{kind}`", rules)
            self.assertIn(f"| {emoji} | `{kind}` |", standard)


class Commits(WithGitHub):
    def test_only_the_branch_s_own_commits_are_checked(self):
        self.move_main("b.txt", "two\n")
        self.git("merge", "-q", "--no-edit", "main")
        self.assertEqual(self.call(writing, "commits"), (0, "1 commits, 0 to reword\n"))
        self.commit("c.txt", "x\n", "feat: x")
        code, out = self.call(writing, "commits")
        self.assertEqual(code, 1)
        self.assertIn("2 commits, 1 to reword", out)


class Notes(WithGitHub):
    def notes(self, *notes):
        file = self.tmp / "notes.json"
        text = {"purpose": "p", "changed": "c", "why": "w"}
        file.write_text(json.dumps([text | note for note in notes]))
        return self.call(writing, "notes", "1", str(file))

    def test_notes_are_posted_once_and_refreshed_in_place(self):
        both = {"path": "a.py"}, {"path": "a.py", "line": 3, "key": "gate"}
        code, out = self.notes(*both)
        self.assertEqual((code, out), (0, "2 new, 0 changed, 0 same\nNo note yet:\n  b.py\n"))
        whole, line = self.gh()["comments"]
        self.assertEqual((whole["subject_type"], whole["commit_id"]), ("file", self.head))
        self.assertNotIn("line", whole)
        self.assertEqual((line["line"], line["side"]), (3, "RIGHT"))
        self.assertNotIn("subject_type", line)

        self.assertIn("0 new, 0 changed, 2 same", self.notes(*both)[1])
        self.assertEqual(self.gh()["writes"], 2)
        self.assertIn("0 new, 1 changed, 1 same", self.notes(both[0] | {"why": "new"}, both[1])[1])
        self.assertEqual(len(self.gh()["comments"]), 2)
        self.assertIn("**Why it matters:** new", self.gh()["comments"][0]["body"])

    def test_a_comment_of_somebody_else_is_never_changed(self):
        theirs = {"id": 1, "path": "a.py", "user": "you", "body": "<!-- tnkit:author-note v1 key=file-summary -->\nx"}
        self.gh(comments=[theirs])
        self.assertIn("1 new, 0 changed", self.notes({"path": "a.py"})[1])
        self.assertEqual(self.gh()["comments"][0], theirs)

    def test_one_wrong_note_posts_nothing(self):
        for wrong, message in (
            ({"path": "gone.py"}, "not a changed file"),
            ({"path": "b.py", "line": 3}, "needs its own `key`"),
            ({"path": "b.py", "key": "gate"}, "needs its own `key`"),
            ({"path": "b.py", "why": ""}, "missing why"),
            ({"path": "a.py"}, "given twice"),
        ):
            with self.subTest(message):
                code, out = self.notes({"path": "a.py"}, wrong)
                self.assertEqual(code, 1)
                self.assertIn(message, out)
                self.assertEqual(self.gh()["writes"], 0)


if __name__ == "__main__":
    unittest.main()
