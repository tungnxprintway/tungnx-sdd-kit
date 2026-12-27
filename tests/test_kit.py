"""Offline tests: managed text blocks and the source id trace."""

import contextlib
import importlib.util
import io
import json
import os
import shutil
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


sys.path.insert(0, str(KIT / "bin"))
kit = load("sdd_kit", KIT / "bin/sdd-kit")
trace = load("trace", KIT / "skills/tnkit-plan/scripts/trace.py")
graph = load("graph", KIT / "skills/tnkit-plan/scripts/graph.py")


class Blocks(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.file = Path(tmp.name) / "AGENTS.md"

    def test_install_update_remove_keeps_surrounding_text(self):
        self.file.write_text("# Mine\n\nrule\n")
        kit.set_block(self.file, "one")
        self.file.write_text(self.file.read_text() + "\n## After\n")
        kit.set_block(self.file, "two")
        text = self.file.read_text()
        self.assertNotIn("one", text)
        self.assertLess(text.index("rule"), text.index("two"))
        self.assertLess(text.index("two"), text.index("## After"))
        kit.set_block(self.file, None)
        self.assertEqual(self.file.read_text(), "# Mine\n\nrule\n\n## After\n")

    def test_same_content_is_not_rewritten(self):
        kit.set_block(self.file, "one")
        self.assertFalse(kit.set_block(self.file, "one"))

    def test_file_created_only_for_the_block_is_removed_with_it(self):
        kit.set_block(self.file, "one")
        kit.set_block(self.file, None)
        self.assertFalse(self.file.exists())

    def test_broken_markers_are_refused(self):
        self.file.write_text("<!-- sdd-kit:start -->\nhalf\n")
        with self.assertRaises(kit.KitError):
            kit.set_block(self.file, "one")


class Ownership(unittest.TestCase):
    """Uninstall and init must leave alone whatever the kit did not create."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "repo"
        self.root.mkdir()
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        # A regression in these tests must never install anything on the real machine.
        home = mock.patch.dict(os.environ, HOME=tmp.name)
        home.start()
        self.addCleanup(home.stop)

    def write(self, files):
        for name, text in files.items():
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)

    def snapshot(self):
        return {str(p.relative_to(self.root)): p.read_bytes() for p in self.root.rglob("*") if p.is_file() and ".git" not in p.parts}

    def quietly(self, func, *args):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            func(*args)
        return out.getvalue()

    def connect(self):
        self.quietly(kit.connect_repo, self.root, ["claude-code"], True)

    def test_uninstall_leaves_a_foreign_repo_untouched(self):
        lock = {"version": 2, "skills": {"writing-plans": {"source": "obra/superpowers", "sourceType": "github"}}}
        self.write(
            {
                "openspec/config.yaml": "schema: mine\n",
                "openspec/schemas/mine/schema.yaml": "name: mine\n",
                ".agents/skills/writing-plans/SKILL.md": "mine",
                "skills-lock.json": json.dumps(lock),
                "CLAUDE.md": "@AGENTS.md\n",
            }
        )
        before = self.snapshot()
        self.assertIn("không đụng gì", self.quietly(kit.uninstall, [self.root], False))
        self.assertEqual(self.snapshot(), before)

    def test_uninstall_removes_an_unchanged_setup(self):
        self.connect()
        self.quietly(kit.uninstall, [self.root], False)
        self.assertEqual(self.snapshot(), {})
        self.assertFalse((self.root / "openspec").exists())

    def test_uninstall_keeps_openspec_once_anything_in_it_is_yours(self):
        for name in ("openspec/config.yaml", "openspec/schemas/sdd/schema.yaml", "openspec/notes.txt"):
            with self.subTest(name):
                self.connect()
                self.write({name: "mine\n"})
                expected = {k: v for k, v in self.snapshot().items() if k.startswith("openspec/")}
                self.quietly(kit.uninstall, [self.root], False)
                self.assertEqual(self.snapshot(), expected)
                shutil.rmtree(self.root / "openspec")

    def lock(self, source, kind="github"):
        names = ("sdd-start", "tnkit-start")
        self.write({"skills-lock.json": json.dumps({"skills": {n: {"source": source, "sourceType": kind} for n in names}})})
        return kit.Place(self.root)

    def test_only_skills_from_this_kit_count_as_its_own(self):
        local = os.path.relpath(KIT, self.root.resolve())
        for source, kind in (
            (kit.KIT_REPO, "github"),
            (f"git@github.com:{kit.KIT_REPO}.git", "git"),
            (f"https://github.com/{kit.KIT_REPO}.git", "git"),
            (local, "local"),
        ):
            with self.subTest(source):
                self.assertEqual(self.lock(source, kind).kit_skills(), {"sdd-start", "tnkit-start"})
        for source, kind in (
            ("someone/else", "github"),
            ("git@github.com:someone/tungnx-sdd-kit.git", "git"),
            (f"https://example.com/{kit.KIT_REPO}", "git"),
            ("../elsewhere", "local"),
        ):
            with self.subTest(source):
                self.assertEqual(self.lock(source, kind).kit_skills(), set())

    def test_a_namesake_from_elsewhere_is_neither_replaced_nor_removed(self):
        place = self.lock("someone/else")
        self.write({".agents/skills/tnkit-start/SKILL.md": "theirs"})
        before = self.snapshot()
        with self.assertRaisesRegex(kit.KitError, r"tnkit-start \(từ someone/else\)"):
            kit.refuse_conflicts(place, kit.load_versions(), set(kit.KIT_SKILLS), set())
        self.assertIn("không đụng gì", self.quietly(kit.uninstall, [self.root], False))
        self.assertIn("tnkit-start: chưa cài", kit.diagnose_skills(place, kit.load_versions()))
        self.assertEqual(self.snapshot(), before)

    def test_nothing_is_added_or_removed_when_edits_cannot_be_ruled_out(self):
        place, versions = self.lock(kit.KIT_REPO), kit.load_versions()
        self.write({".agents/skills/tnkit-start/notes.md": "mine"})
        failed = '[{"status": "failed", "error": "Invalid lock"}]'
        missing = '[{"name": "tnkit-start", "status": "missing"}]'
        for output, message in (("", "không kiểm tra được"), (failed, "không kiểm tra được"), (missing, "sửa tay.*: tnkit-start")):
            for act in (
                lambda: kit.remove_skills(place, versions),
                lambda: kit.add_skills(place, versions, [], []),
            ):
                done = subprocess.CompletedProcess([], 1, output, "")
                with self.subTest(output), mock.patch.object(kit, "run", return_value=done) as run:
                    with self.assertRaisesRegex(kit.KitError, message):
                        act()
                    ran = {word for call in run.call_args_list for word in call.args[0]}
                    self.assertFalse(ran & {"add", "remove"})

    def test_setup_renames_skills_in_an_edited_config(self):
        self.write({"openspec/config.yaml": "schema: sdd\n# mine: sdd-plan\nrules: use `sdd-plan`\n"})
        self.connect()
        text = (self.root / "openspec/config.yaml").read_text()
        self.assertEqual(text, "schema: sdd\n# mine: sdd-plan\nrules: use `tnkit-plan`\n")

    def test_init_refuses_an_openspec_it_did_not_create(self):
        for files in (
            {"openspec/config.yaml": "schema: mine\n"},
            {"openspec/config.yaml": "schema: sdd\n", "openspec/schemas/sdd/schema.yaml": "name: sdd\n"},
            {"openspec/specs/a/spec.md": "x\n"},
        ):
            with self.subTest(sorted(files)):
                self.write(files)
                before = self.snapshot()
                with self.assertRaises(kit.KitError):
                    kit.install([self.root], ["claude-code"], False)
                self.assertEqual(self.snapshot(), before)
                shutil.rmtree(self.root / "openspec")


class Trace(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.change = self.root / "change"
        (self.change / "specs/a").mkdir(parents=True)
        self.prd("final", "E01 CAP-1 CAP-2 INV-1")
        self.source("E01, CAP-1, INV-1", "CAP-2 (later)")
        (self.change / "specs/a/spec.md").write_text("### Requirement: x (CAP-1)\n")
        (self.change / "tasks.md").write_text("## Global Constraints\n- INV-1\n")

    def prd(self, status, body):
        (self.root / "prd.md").write_text(f"---\ntitle: x\nstatus: {status}\n---\n{body}\n")

    def source(self, ids, dropped):
        (self.change / "proposal.md").write_text(
            f"## Why\nx\n\n## Source\n\n- Document: prd.md\n- IDs: {ids}\n- Out of scope: {dropped}\n\n## Impact\nCAP-9\n"
        )

    def problems(self):
        return "\n".join(trace.trace(self.change, self.root))

    def test_covered(self):
        self.assertEqual(self.problems(), "")

    def test_no_source_section(self):
        (self.change / "proposal.md").write_text("## Why\nx\n")
        self.assertEqual(self.problems(), "")

    def test_claimed_but_not_planned(self):
        self.source("E01, CAP-1, CAP-2, INV-1", "none")
        self.assertIn("CAP-2: not referenced", self.problems())

    def test_id_prefix_is_not_a_match(self):
        self.prd("final", "E01 CAP-1 CAP-12")
        self.source("CAP-1, CAP-12", "none")
        self.assertIn("CAP-12: not referenced", self.problems())

    def test_id_unknown_to_the_source(self):
        self.prd("final", "E01 CAP-1 CAP-2")
        self.assertIn("INV-1: not found in the source", self.problems())

    def test_id_of_the_epic_left_out_of_the_proposal(self):
        self.prd("final", "INV-1 CAP-2\n### E01: Guard\nCAP-1, CAP-3, needs E02\n### E02: Other\nCAP-4\n")
        self.assertEqual(self.problems(), "CAP-3: in prd.md for this epic, but neither delivered nor out of scope")

    def test_epic_prd_requirements_keep_their_prefix(self):
        (self.root / "prd.md").write_text(
            "---\ntemplate: prd-epic\nstatus: final\n---\n<!-- E01-REQ-99 -->\n"
            "E01-REQ-01 E01-REQ-02 E02-REQ-01 E02-REQ-03\n"
        )
        self.source("E01, E01-REQ-01", "none")
        (self.change / "tasks.md").write_text("E02-REQ-01\n")
        problems = self.problems()
        self.assertIn("E01-REQ-01: not referenced", problems)
        self.assertIn("E01-REQ-02: in prd.md for this epic", problems)
        self.assertNotIn("REQ-99", problems)
        self.assertNotIn("E02", problems)

    def test_draft_and_missing_source(self):
        self.prd("draft", "E01 CAP-1 CAP-2 INV-1")
        self.assertIn("status is draft", self.problems())
        (self.root / "prd.md").write_text("E01 CAP-1 CAP-2 INV-1\n\n---\nstatus: final\n---\n")
        self.assertIn("status is missing", self.problems())
        (self.root / "prd.md").unlink()
        self.assertIn("source document not found", self.problems())


def task(number, blocked="none", files="", done=False):
    line = f"**Blocked by:** {blocked}\n\n" if blocked is not None else ""
    touched = "".join(f"- Modify: {file}\n" for file in files.split())
    return f"### Task {number}: x\n\n{line}**Files:**\n{touched}\n- [{'x' if done else ' '}] **Step 1: x**\n\n"


class Graph(unittest.TestCase):
    def run_on(self, *tasks):
        with tempfile.TemporaryDirectory() as tmp:
            plan = Path(tmp) / "tasks.md"
            plan.write_text("# Plan\n\n---\n\n" + "".join(tasks))
            out = io.StringIO()
            with mock.patch.object(sys, "argv", ["graph.py", str(plan)]), contextlib.redirect_stdout(out):
                return graph.main(), out.getvalue()

    def test_ready_follows_the_ticks(self):
        chain = [task(2, "Task 1"), task(3, "Task 1 (same type, see design)"), task(4, "Task 2, Task 3")]
        code, out = self.run_on(task(1), *chain)
        self.assertEqual(code, 0)
        self.assertIn("Widest: 2\nReady: Task 1\n", out)
        self.assertIn("Ready: Task 2, Task 3\n", self.run_on(task(1, done=True), *chain)[1])
        done = [task(1, done=True), task(2, "Task 1", done=True)]
        self.assertIn("Ready: Task 3\n", self.run_on(*done, *chain[1:])[1])
        self.assertIn("Ready: none\n", self.run_on(task(1, done=True))[1])

    def test_a_half_ticked_task_is_not_done(self):
        half = task(1, done=True) + "- [ ] **Step 2: y**\n\n"
        self.assertIn("Ready: Task 1\n", self.run_on(half, task(2, "Task 1"))[1])

    def test_blockers_that_cannot_be_used_are_refused(self):
        for blocked, message in (
            (None, "no `**Blocked by:**` line"),
            ("", "no `**Blocked by:**` line"),
            ("the parser", "cannot read `the parser`"),
            ("Task 9", "Task 9, which is not in this plan"),
            ("Task 2", "Task 2, which does not come before it"),
            ("Task 3", "Task 3, which does not come before it"),
        ):
            with self.subTest(blocked):
                code, out = self.run_on(task(1), task(2, blocked), task(3))
                self.assertEqual(code, 1)
                self.assertIn(message, out)

    def test_a_shared_file_needs_an_edge(self):
        code, out = self.run_on(task(1, files="`a.py:3-9`"), task(2, files="`b.py` `a.py`"))
        self.assertEqual(code, 1)
        self.assertIn("Task 1 and Task 2 may run together but both touch a.py", out)
        # An edge through another task is enough.
        chain = task(1, files="`a.py`"), task(2, "Task 1"), task(3, "Task 2", files="`a.py`")
        self.assertEqual(self.run_on(*chain)[0], 0)

    def test_remarks_after_a_path_are_not_files(self):
        names = graph.paths("`app/(shop)/page.tsx:1-20`, `b.py` (add `total`)")
        self.assertEqual(names, {"app/(shop)/page.tsx", "b.py"})

    def test_examples_in_code_and_closing_sections_are_not_tasks(self):
        fenced = "````markdown\n```\n### Task 7: example\n- [ ] **Step 1: x**\n```\n````\n"
        closing = "## Closing checks\n\n- [ ] not a step of Task 1\n"
        code, out = self.run_on(task(1, done=True), fenced, closing)
        self.assertEqual((code, out.splitlines()[0]), (0, "1 tasks, 1 done"))

    def test_a_plan_without_tasks_is_refused(self):
        self.assertEqual(self.run_on("## Notes\n")[0], 1)


if __name__ == "__main__":
    unittest.main()
