"""Installs the pinned versions for real and checks every place where two tools meet.

Needs network, Node, git and uv. A failure after `sdd-kit upstream bump` means the new
version broke a bridge: fix the overlay or the skill, or stay on the old pin.
"""

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
VERSIONS = json.loads((KIT / "versions.json").read_text())
OPENSPEC = f"@fission-ai/openspec@{VERSIONS['sources']['openspec']['tag'].removeprefix('v')}"

PROPOSAL = """# Proposal

## Why

Production must refuse partial selections, because facts then rebuild on stale rows.

## Source

- Document: prd.md
- IDs: E01, CAP-1

## What Changes

- The launcher exits 2.

## Capabilities

### New Capabilities
- `run-shape`: which selections production accepts

### Modified Capabilities

## Impact

Launchers.
"""
SPEC = """# Spec Delta

## Purpose

States which selections the production launchers accept, and what they do otherwise.

## ADDED Requirements

### Requirement: Partial selections are refused
The launcher SHALL exit 2 on a partial selection in production (CAP-1).

#### Scenario: staging only
- **WHEN** the operator selects staging only
- **THEN** the launcher exits 2
"""


class Seams(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        cls.addClassCleanup(shutil.rmtree, cls.tmp, ignore_errors=True)
        home = cls.tmp / "home"
        (home / "bin").mkdir(parents=True)
        shim = home / "bin/openspec"
        shim.write_text(f'#!/bin/sh\nexec npx --yes {OPENSPEC} "$@"\n')
        shim.chmod(0o755)
        cls.env = os.environ | {
            "HOME": str(home),
            "PATH": f"{home}/bin:{os.environ['PATH']}",
            "SDD_KIT_SOURCE": str(KIT),
            "OPENSPEC_TELEMETRY": "0",
            "DO_NOT_TRACK": "1",
            "npm_config_cache": str(cls.tmp / "npm"),
            "npm_config_update_notifier": "false",
        }
        cls.repo = cls.new_repo("repo")
        (cls.repo / "AGENTS.md").write_text("# Mine\n")
        cls.kit("init", cls.repo)
        cls.skills = cls.repo / ".agents/skills"

    @classmethod
    def new_repo(cls, name):
        repo = cls.tmp / name
        repo.mkdir()
        cls.sh(repo, "git", "init", "-q", "-b", "main")
        return repo

    @classmethod
    def sh(cls, cwd, *cmd, ok=True):
        done = subprocess.run([str(c) for c in cmd], cwd=cwd, env=cls.env, text=True, capture_output=True)
        if ok and done.returncode:
            raise AssertionError(f"{cmd} exited {done.returncode}\n{done.stdout}\n{done.stderr}")
        return done

    @classmethod
    def kit(cls, *args, ok=True):
        return cls.sh(cls.tmp, KIT / "bin/sdd-kit", *args, ok=ok)

    def make_change(self, name):
        change = self.repo / "openspec/changes" / name
        self.sh(self.repo, "openspec", "new", "change", name)
        (change / "specs/run-shape").mkdir(parents=True)
        (change / "proposal.md").write_text(PROPOSAL)
        (change / "specs/run-shape/spec.md").write_text(SPEC)
        plan = (self.repo / "openspec/schemas/sdd/templates/tasks.md").read_text()
        (change / "tasks.md").write_text(plan + "\n### Task 2: Document it\n\n- [ ] **Step 1: Update the doc**\n")
        (self.repo / "prd.md").write_text("---\nstatus: final\n---\nE01 CAP-1\n")
        return change

    def test_every_agent_folder_has_every_skill(self):
        expected = {s for src in VERSIONS["sources"].values() if src["target"] == "repo" for s in src["skills"]}
        expected |= {"sdd-start", "sdd-plan", "sdd-finish"}
        for folder in (".agents/skills", ".claude/skills"):
            found = {p.parent.name for p in (self.repo / folder).glob("*/SKILL.md")}
            self.assertEqual(found, expected, folder)

    def test_plan_template_still_matches_writing_plans(self):
        upstream = (self.skills / "writing-plans/SKILL.md").read_text()
        template = (KIT / "overlay/tasks.md").read_text()
        for line in template.splitlines():
            if line.startswith(("> **For", "## ")):
                self.assertIn(line, upstream)
        for label in ("**Goal:**", "**Architecture:**", "**Tech Stack:**", "**Spec:**", "**Files:**", "**Interfaces:**"):
            self.assertIn(label, template)
            self.assertIn(label, upstream)
        self.assertIn("### Task N:", upstream)
        self.assertIn("User preferences for plan location override this default", upstream)

    def test_one_plan_file_serves_both_tools_until_archive(self):
        change = self.make_change("guard-run-shape")
        rel = change.relative_to(self.repo)
        self.sh(self.repo, "openspec", "validate", "--all", "--strict")
        self.sh(self.repo, "python3", self.skills / "sdd-plan/scripts/trace.py", rel)

        def progress():
            out = self.sh(self.repo, "openspec", "instructions", "apply", "--change", change.name, "--json").stdout
            return json.loads(out)["progress"]

        self.assertEqual((progress()["total"], progress()["complete"]), (5, 0))
        self.sh(self.repo, "git", "add", "-A")
        self.sh(self.repo, "git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "wip")
        script = self.skills / "subagent-driven-development/scripts/task-brief"
        self.sh(self.repo, "bash", script, rel / "tasks.md", "2")
        briefs = list((self.repo / ".superpowers").rglob("task-2-brief.md"))
        self.assertEqual(len(briefs), 1)
        self.assertIn("Update the doc", briefs[0].read_text())
        self.assertNotIn(".superpowers", self.sh(self.repo, "git", "status", "--short").stdout)

        plan = change / "tasks.md"
        plan.write_text(plan.read_text().replace("- [ ] **", "- [x] **"))
        self.assertEqual(progress()["remaining"], 0)
        self.sh(self.repo, "openspec", "archive", change.name, "--yes")
        self.assertIn("SHALL exit 2", (self.repo / "openspec/specs/run-shape/spec.md").read_text())
        self.sh(self.repo, "openspec", "validate", "--all", "--strict")

    def test_lightweight_lesson_mode_still_exists(self):
        skill = self.skills / "ce-compound"
        self.assertIn("mode:non-interactive depth:lightweight", (skill / "SKILL.md").read_text())
        self.assertIn(
            "If `CONCEPTS.md` does not exist, defer creation", (skill / "references/lightweight.md").read_text()
        )

    def test_finishing_still_offers_a_pull_request(self):
        self.assertRegex((self.skills / "finishing-a-development-branch/SKILL.md").read_text(), r"(?i)pull request")

    def test_doctor_restore_and_local_edits(self):
        self.assertIn("matches the kit", self.kit("doctor", self.repo).stdout)
        lock = (self.repo / "skills-lock.json").read_bytes()
        shutil.rmtree(self.repo / ".agents/skills")
        shutil.rmtree(self.repo / ".claude/skills")
        self.assertIn("missing; run restore", self.kit("doctor", self.repo, ok=False).stdout)
        self.kit("restore", self.repo)
        self.assertEqual((self.repo / "skills-lock.json").read_bytes(), lock)

        skill = self.skills / "writing-plans/SKILL.md"
        original = skill.read_text()
        skill.write_text(original + "\nmine\n")
        self.assertIn("writing-plans: edited locally", self.kit("doctor", self.repo, ok=False).stdout)
        refused = self.kit("init", self.repo, ok=False)
        self.assertEqual(refused.returncode, 2)
        self.assertTrue(skill.read_text().endswith("mine\n"))
        skill.write_text(original)

    def test_uninstall_returns_the_repo_to_its_original_files(self):
        repo = self.new_repo("removed")
        (repo / "AGENTS.md").write_text("# Mine\n")
        self.kit("init", repo)
        self.kit("init", repo)
        self.kit("uninstall", repo)
        left = {str(p.relative_to(repo)) for p in repo.rglob("*") if p.is_file() and ".git" not in p.parts}
        left.discard("skills-lock.json")
        self.assertEqual(left, {"AGENTS.md", "CLAUDE.md"})
        self.assertEqual((repo / "AGENTS.md").read_text(), "# Mine\n")

    def test_same_named_skill_from_elsewhere_is_not_overwritten(self):
        repo = self.new_repo("foreign")
        mine = repo / ".claude/skills/writing-plans/SKILL.md"
        mine.parent.mkdir(parents=True)
        mine.write_text("mine")
        self.assertEqual(self.kit("init", repo, ok=False).returncode, 2)
        self.assertEqual(mine.read_text(), "mine")

    def test_planning_folder_has_the_document_templates(self):
        folder = self.tmp / "planning"
        self.kit("planning", folder, "--repo", self.repo)
        self.kit("planning", folder, "--repo", self.repo)
        self.assertTrue((folder / "_bmad/config.toml").is_file())
        self.assertIn("`../repo`", (folder / "AGENTS.md").read_text())
        templates = folder / ".agents/skills/bmod-method/doc-templates"
        prd = (templates / "template-prd.md").read_text()
        for token in ("status: draft", "CAP-N", "INV-N", "E01"):
            self.assertIn(token, prd)
        self.assertIn("AD-1", (templates / "template-arch-spine.md").read_text())


if __name__ == "__main__":
    unittest.main()
