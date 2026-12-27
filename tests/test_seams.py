"""Installs the pinned versions for real and checks every place where two tools meet.

Needs network, Node, git and uv. A failure after `sdd-kit upstream bump` means the new
version broke a bridge: fix the overlay or the skill, or stay on the old pin.
"""

import json
import os
import pty
import re
import select
import shutil
import signal
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
VERSIONS = json.loads((KIT / "versions.json").read_text())
OPENSPEC = f"@fission-ai/openspec@{VERSIONS['sources']['openspec']['tag'].removeprefix('v')}"



def drive(command, cwd, env, keys, limit=240):
    """Run a command in a terminal and send one answer each time it waits for input."""
    pid, fd = pty.fork()
    if pid == 0:
        os.chdir(cwd)
        os.execve(str(command[0]), [str(c) for c in command], env)
    output, seen, deadline = b"", 0, time.time() + limit
    while time.time() < deadline:
        if select.select([fd], [], [], 0.2)[0]:
            try:
                chunk = os.read(fd, 65536)
            except OSError:
                break
            if not chunk:
                break
            output += chunk
        elif keys and output.count("◆".encode()) > seen:
            seen = output.count("◆".encode())
            for key in re.findall(r"\x1b\[.|.", keys.pop(0), re.S):
                os.write(fd, key.encode())
                time.sleep(0.05)
    else:
        os.kill(pid, signal.SIGKILL)
    return output.decode(), os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1])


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
        cls.kit("setup", cls.repo)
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
        (change / "tasks.md").write_text(plan + "\n### Task 2: Document it\n\n**Blocked by:** Task 1\n\n- [ ] **Step 1: Update the doc**\n")
        (self.repo / "prd.md").write_text("---\nstatus: final\n---\nE01 CAP-1\n")
        return change

    def test_every_agent_folder_has_every_skill(self):
        expected = {s for src in VERSIONS["sources"].values() if src["target"] == "repo" for s in src["skills"]}
        expected |= {p.parent.name for p in KIT.glob("skills/*/SKILL.md")}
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
        self.sh(self.repo, "python3", self.skills / "tnkit-plan/scripts/trace.py", rel)
        graph = self.sh(self.repo, "python3", self.skills / "tnkit-plan/scripts/graph.py", rel / "tasks.md").stdout
        self.assertIn("Ready: Task 1\n", graph)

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

    def test_parallel_execution_still_finds_what_it_borrows(self):
        text = (KIT / "skills/tnkit-execute/SKILL.md").read_text()
        borrowed = set(re.findall(r"SDD/([\w./-]+\.md|scripts/[\w-]+)", text))
        self.assertLessEqual({"implementer-prompt.md", "references/final-review.md", "scripts/task-brief"}, borrowed)
        for name in borrowed:
            self.assertTrue((self.skills / "subagent-driven-development" / name).is_file(), name)
        self.assertIn("## Model Selection", (self.skills / "subagent-driven-development/SKILL.md").read_text())

    def test_the_ledger_is_still_found_after_the_archive(self):
        repo = self.new_repo("ledger")
        plan = repo / "openspec/changes/a/tasks.md"
        plan.parent.mkdir(parents=True)
        plan.write_text("### Task 1: x\n")
        script = self.skills / "subagent-driven-development/scripts/sdd-workspace"
        folder = self.sh(repo, "bash", script, plan.relative_to(repo)).stdout
        shutil.rmtree(plan.parent)
        self.assertEqual(self.sh(repo, "bash", script, plan.relative_to(repo)).stdout, folder)

    def test_lightweight_lesson_mode_still_exists(self):
        skill = self.skills / "ce-compound"
        self.assertIn("mode:non-interactive depth:lightweight", (skill / "SKILL.md").read_text())
        self.assertIn(
            "If `CONCEPTS.md` does not exist, defer creation", (skill / "references/lightweight.md").read_text()
        )

    def test_large_work_skills_still_call_only_installed_skills(self):
        called = set()
        for name in ("wayfinder", "grill-with-docs"):
            text = (self.skills / name / "SKILL.md").read_text()
            # tnkit-start hands these two to the user instead of invoking them.
            self.assertIn("disable-model-invocation: true", text, name)
            for call in re.findall(r"Skill tool[^.\n]*", text):
                called |= set(re.findall(r'"([a-z-]+)"', call))
        self.assertEqual(called, {"grilling", "domain-modeling", "research", "prototype"})
        for name in called:
            self.assertNotIn("disable-model-invocation", (self.skills / name / "SKILL.md").read_text(), name)
        wayfinder = (self.skills / "wayfinder/SKILL.md").read_text()
        tracker = (self.skills / "tnkit-start/references/issue-tracker.md").read_text()
        self.assertIn('"Wayfinding operations"', wayfinder)
        self.assertIn("## Wayfinding operations", tracker)
        for label in ("wayfinder:map", "research", "prototype", "grilling", "task"):
            self.assertIn(label, wayfinder)
            self.assertIn(label, tracker)

    def test_review_prompts_and_pr_checks_are_where_the_rules_say(self):
        for path in ("requesting-code-review/code-reviewer.md", "subagent-driven-development/task-reviewer-prompt.md"):
            self.assertTrue((self.skills / path).is_file(), path)
        for name in ("pr-security-review", "blast-radius"):
            self.assertNotIn("disable-model-invocation", (self.skills / name / "SKILL.md").read_text(), name)
        self.assertIn("origin/HEAD", (self.skills / "pr-security-review/SKILL.md").read_text())
        self.assertTrue((self.skills / "tnkit-writing/LICENSE").is_file())

    def test_architecture_skill_still_calls_only_installed_skills(self):
        skill = self.skills / "improve-codebase-architecture"
        called = set(re.findall(r'"([a-z-]+)"', " ".join(re.findall(r"Skill tool[^.\n]*", (skill / "SKILL.md").read_text()))))
        self.assertEqual(called, {"codebase-design", "grilling", "domain-modeling"})
        for name in called:
            self.assertTrue((self.skills / name / "SKILL.md").is_file(), name)
        # tnkit-start tells the agent to replace this setting.
        self.assertIn('securityLevel: "loose"', (skill / "HTML-REPORT.md").read_text())

    def test_change_without_new_behavior_goes_through_the_backbone(self):
        name = "rename-variable"
        change = self.repo / "openspec/changes" / name
        self.sh(self.repo, "openspec", "new", "change", name)
        with (change / ".openspec.yaml").open("a") as file:
            file.write("skip_specs: true\n")
        (change / "proposal.md").write_text(
            "# Proposal\n\n## Why\n\nThe name hides what the variable holds, which slows down readers.\n\n"
            "## What Changes\n\n- Rename it.\n\n## Capabilities\n\n### New Capabilities\n\n"
            "### Modified Capabilities\n\n## Impact\n\nOne file.\n"
        )
        plan = (self.repo / "openspec/schemas/sdd/templates/tasks.md").read_text()
        (change / "tasks.md").write_text(plan.replace("- [ ] **", "- [x] **"))
        self.sh(self.repo, "openspec", "validate", name, "--strict")
        self.sh(self.repo, "openspec", "archive", name, "--yes")
        self.assertFalse(change.exists())

    def test_doctor_reinstall_and_local_edits(self):
        self.assertIn("khớp với kit", self.kit("doctor", self.repo).stdout)
        lock = (self.repo / "skills-lock.json").read_bytes()
        shutil.rmtree(self.repo / ".agents/skills")
        shutil.rmtree(self.repo / ".claude/skills")
        self.assertIn("thiếu; chạy setup", self.kit("doctor", self.repo, ok=False).stdout)
        self.kit("setup", self.repo)
        self.assertEqual((self.repo / "skills-lock.json").read_bytes(), lock)

        skill = self.skills / "writing-plans/SKILL.md"
        original = skill.read_text()
        skill.write_text(original + "\nmine\n")
        self.assertIn("writing-plans: đã bị sửa tay", self.kit("doctor", self.repo, ok=False).stdout)
        self.assertEqual(self.kit("setup", self.repo, ok=False).returncode, 1)
        self.assertTrue(skill.read_text().endswith("mine\n"))
        skill.write_text(original)

    def test_fresh_clone_gets_the_locked_versions_not_an_upgrade(self):
        repo = self.new_repo("clone")
        self.kit("setup", repo)
        add = ["npx", "--yes", f"skills@{VERSIONS['skills_cli']}", "add"]
        flags = ["-a", "universal", "-a", "claude-code", "-y"]
        self.sh(repo, *add, "obra/superpowers#v7.0.2", "--skill", "writing-plans", *flags)
        self.sh(repo, *add, "anthropics/skills", "--skill", "webapp-testing", *flags)
        lock = (repo / "skills-lock.json").read_bytes()
        skill = repo / ".agents/skills/writing-plans/SKILL.md"
        old = skill.read_bytes()
        for name in (".agents", ".claude"):
            shutil.rmtree(repo / name)

        first = self.kit("setup", repo).stdout
        self.assertIn("đúng bản repo đã ghim", first)
        self.assertIn("chạy setup lần nữa", first)
        self.assertEqual((repo / "skills-lock.json").read_bytes(), lock)
        self.assertEqual(skill.read_bytes(), old)
        self.assertTrue((repo / ".claude/skills/webapp-testing/SKILL.md").is_file())

        self.kit("setup", repo)
        self.assertNotEqual(skill.read_bytes(), old)
        locked = json.loads((repo / "skills-lock.json").read_text())["skills"]
        self.assertEqual(locked["writing-plans"]["commit"], VERSIONS["sources"]["superpowers"]["commit"])
        self.assertIn("webapp-testing", locked)

    def test_setup_replaces_the_former_skill_names(self):
        repo = self.new_repo("former")
        old = ["sdd-start", "sdd-plan", "sdd-finish", "sdd-help"]
        picks = [flag for name in old for flag in ("--skill", name)]
        add = ["npx", "--yes", f"skills@{VERSIONS['skills_cli']}", "add", "tungnxprintway/tungnx-sdd-kit#ce3f1a8a022ea5000d44fa1739b0dcf1c5fa1d26"]
        self.sh(repo, *add, *picks, "-a", "universal", "-a", "claude-code", "-y")
        self.assertIn("sdd-plan: tên cũ của tnkit-plan", self.kit("doctor", repo, ok=False).stdout)
        self.kit("setup", repo)
        self.assertIn("khớp với kit", self.kit("doctor", repo).stdout)
        for folder in (".agents/skills", ".claude/skills"):
            self.assertEqual([n for n in old if (repo / folder / n).exists()], [], folder)
            self.assertTrue((repo / folder / "tnkit-plan/SKILL.md").is_file(), folder)
        self.assertFalse(set(old) & json.loads((repo / "skills-lock.json").read_text())["skills"].keys())

    def test_setup_removes_a_skill_the_kit_dropped(self):
        repo = self.new_repo("dropped")
        self.kit("setup", repo)
        name, source = "finishing-a-development-branch", VERSIONS["sources"]["superpowers"]
        add = ["npx", "--yes", f"skills@{VERSIONS['skills_cli']}", "add", f"{source['repo']}#{source['commit']}"]
        self.sh(repo, *add, "--skill", name, "-a", "universal", "-a", "claude-code", "-y")
        self.assertIn(f"{name}: kit không dùng nữa", self.kit("doctor", repo, ok=False).stdout)
        self.kit("setup", repo)
        for folder in (".agents/skills", ".claude/skills"):
            self.assertFalse((repo / folder / name).exists(), folder)
        self.assertIn("khớp với kit", self.kit("doctor", repo).stdout)

    def test_setup_after_pulling_a_lock_someone_else_updated(self):
        repo = self.new_repo("pulled")
        self.sh(repo, "git", "config", "user.email", "t@t")
        self.sh(repo, "git", "config", "user.name", "t")
        self.kit("setup", repo)
        source, dropped = VERSIONS["sources"]["superpowers"], "finishing-a-development-branch"
        add = ["npx", "--yes", f"skills@{VERSIONS['skills_cli']}", "add"]
        flags = ["-a", "universal", "-a", "claude-code", "-y"]
        self.sh(repo, *add, f"{source['repo']}#{source['commit']}", "--skill", dropped, *flags)
        self.sh(repo, *add, f"{source['repo']}#v7.0.2", "--skill", "writing-plans", *flags)
        self.sh(repo, "git", "add", "-A")
        self.sh(repo, "git", "commit", "-qm", "before")
        # The pull: the lock moves on, the ignored skill folders stay as they were.
        lock = json.loads((repo / "skills-lock.json").read_text())
        del lock["skills"][dropped]
        current = json.loads((self.repo / "skills-lock.json").read_text())["skills"]
        lock["skills"]["writing-plans"] = current["writing-plans"]
        (repo / "skills-lock.json").write_text(json.dumps(lock, indent=2) + "\n")
        self.sh(repo, "git", "commit", "-qam", "after")
        skills = repo / ".agents/skills"

        report = self.kit("doctor", repo, ok=False).stdout
        for name in (dropped, "writing-plans"):
            self.assertIn(f"{name}: còn bản cũ", report)
        self.assertNotIn("sửa tay", report)

        # A leftover someone edited is theirs: it stays, and setup still updates the rest.
        note = skills / dropped / "SKILL.md"
        original = note.read_text()
        note.write_text(original + "\nmine\n")
        self.kit("setup", repo)
        self.assertTrue(note.read_text().endswith("mine\n"))
        self.assertEqual((skills / "writing-plans/SKILL.md").read_bytes(), (self.skills / "writing-plans/SKILL.md").read_bytes())

        note.write_text(original)
        self.kit("setup", repo)
        for folder in (".agents/skills", ".claude/skills"):
            self.assertFalse((repo / folder / dropped).exists(), folder)
        self.assertIn("khớp với kit", self.kit("doctor", repo).stdout)

    def test_uninstall_returns_the_repo_to_its_original_files(self):
        repo = self.new_repo("removed")
        (repo / "AGENTS.md").write_text("# Mine\n")
        self.kit("setup", repo)
        self.kit("setup", repo)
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
        self.assertEqual(self.kit("setup", repo, ok=False).returncode, 1)
        self.assertEqual(mine.read_text(), "mine")

    def test_guided_install_asks_and_does_everything(self):
        home = self.tmp / "guided-home"
        (home / "code").mkdir(parents=True)
        self.sh(home / "code", "git", "init", "-q", "-b", "main")
        bin_dir = home / "bin"
        bin_dir.mkdir()
        shutil.copy(self.tmp / "home/bin/openspec", bin_dir)
        for name in ("git", "node", "npx", "npm", "python3", "env", "sh", "bash", "uv"):
            if found := shutil.which(name):
                (bin_dir / name).symlink_to(found)
        (bin_dir / "claude").symlink_to("/bin/true")
        env = self.env | {"HOME": str(home), "PATH": f"{bin_dir}:/usr/bin:/bin", "TERM": "xterm"}
        # action, agents (Claude Code detected), scope, repo `code`, BMAD inside, `code` has screens, confirm
        output, code = drive([KIT / "setup"], home, env, ["\r", "\r", "\r", " \r", "\x1b[B\r", " \r", "\r"])
        self.assertEqual(code, 0, output)
        self.assertTrue((home / "code/.claude/skills/tnkit-start/SKILL.md").is_file())
        self.assertTrue((home / "code/openspec/config.yaml").is_file())
        self.assertEqual((home / ".local/bin/sdd-kit").resolve(), KIT / "bin/sdd-kit")
        self.assertRegex(output, r"sdd-kit setup \S*/code --agent claude-code --bmad --ui")
        self.assertTrue((home / "code/.claude/skills/impeccable/SKILL.md").is_file())
        self.assertTrue((home / "code/.claude/skills/bmad-agent-ux-designer/SKILL.md").is_file())

        # The next run keeps the default answer, no BMAD. `code` is ticked: it already has the kit's UI rules.
        output, code = drive([KIT / "setup"], home, env, ["\r", "\r", "\r", " \r", "\r", "\r", "\r"])
        self.assertEqual(code, 0, output)
        self.assertRegex(output, r"gỡ khỏi code")
        self.assertFalse((home / "code/.claude/skills/bmad").exists())
        self.assertTrue((home / "code/.claude/skills/impeccable/SKILL.md").is_file())

    def test_global_install_connects_a_repo_and_uninstalls(self):
        home = self.tmp / "global-home"
        repo = home / "code"
        repo.mkdir(parents=True)
        self.sh(repo, "git", "init", "-q", "-b", "main")
        env = self.env | {"HOME": str(home)}

        def kit(*args):
            return subprocess.run([str(KIT / "bin/sdd-kit"), *map(str, args)], env=env, text=True, capture_output=True)

        agents = ["--agent", "claude-code", "--agent", "antigravity"]
        done = kit("setup", repo, "--global", "--ui", *agents)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertTrue((home / ".agents/skills/impeccable/SKILL.md").is_file())
        # The next setup does not repeat --ui; the repository keeps its UI rules.
        # React Native is not a web interface: without --ui its libraries add no UI skills.
        mobile = home / "mobile"
        mobile.mkdir()
        self.sh(mobile, "git", "init", "-q", "-b", "main")
        (mobile / "package.json").write_text('{"dependencies": {"react": "19", "react-native": "0.80"}}')
        self.assertEqual(kit("setup", repo, mobile, "--global", *agents).returncode, 0)
        self.assertIn("### Screens and interfaces", (repo / "AGENTS.md").read_text())
        self.assertNotIn("### Screens and interfaces", (mobile / "AGENTS.md").read_text())
        self.assertFalse((home / ".agents/skills/vercel-react-best-practices").exists())
        for each in (repo, mobile):
            self.assertIn("khớp với kit", kit("doctor", each).stdout)
        self.assertFalse((repo / ".agents").exists())
        for folder in (".agents/skills", ".claude/skills", ".gemini/config/skills"):
            self.assertTrue((home / folder / "tnkit-plan/SKILL.md").is_file(), folder)
        self.assertTrue((repo / "openspec/schemas/sdd/schema.yaml").is_file())
        skill = home / ".agents/skills/tnkit-plan/SKILL.md"
        original = skill.read_text()
        skill.write_text(original + "mine\n")
        self.assertIn("tnkit-plan: đã bị sửa tay", kit("doctor", repo).stdout)
        self.assertEqual(kit("setup", repo, "--global").returncode, 2)
        self.assertEqual(kit("uninstall", "--global").returncode, 1)
        self.assertTrue(skill.read_text().endswith("mine\n"))
        skill.write_text(original)
        self.assertEqual(kit("uninstall", repo, "--global").returncode, 0)
        self.assertEqual(list(home.glob(".*/skills/*")) + list(home.glob(".gemini/config/skills/*")), [])
        self.assertFalse((repo / "openspec").exists())

    def test_global_install_does_not_replace_a_nested_hermes_skill(self):
        home = self.tmp / "hermes-home"
        mine = home / ".hermes/skills/dev/writing-plans/SKILL.md"
        mine.parent.mkdir(parents=True)
        mine.write_text("mine")
        done = subprocess.run(
            [str(KIT / "bin/sdd-kit"), "setup", "--global"], env=self.env | {"HOME": str(home)}, cwd=home, capture_output=True
        )
        self.assertEqual(done.returncode, 2)
        self.assertEqual(mine.read_text(), "mine")
        self.assertFalse((home / ".agents").exists())

    def test_bmad_inside_a_repo_respects_its_design_system(self):
        repo = self.new_repo("with-bmad")
        (repo / "DESIGN.md").write_text("# Our look\n")
        self.kit("setup", repo, "--bmad")
        self.assertFalse((repo / "_bmad-output").exists())
        self.sh(repo, "git", "add", "-A")
        tracked = self.sh(repo, "git", "ls-files").stdout
        self.assertNotIn("_bmad", tracked)
        self.assertNotIn(".agents", tracked)

        resolve = ["uv", "run", "-q", repo / "_bmad/scripts/resolve_config.py", "--project-root", repo]
        keys = ["--key", "core.output_folder", "--key", "modules.core-tools.design_system"]
        resolved = self.sh(repo, *resolve, *keys).stdout
        self.assertIn("docs/planning", resolved)
        self.assertIn("DESIGN.md", resolved)
        self.assertIn("### BMAD in this repository", (repo / "AGENTS.md").read_text())

        # A plain update keeps BMAD, and a fresh clone gets _bmad/ back.
        self.kit("setup", repo)
        self.assertIn("khớp với kit", self.kit("doctor", repo).stdout)
        config = (repo / "_bmad/config.toml").read_text()
        for name in ("_bmad", ".agents", ".claude"):
            shutil.rmtree(repo / name)
        self.assertIn("_bmad/: thiếu", self.kit("doctor", repo, ok=False).stdout)
        self.kit("setup", repo)
        self.assertEqual((repo / "_bmad/config.toml").read_text(), config)

        # Taking BMAD away keeps what the user wrote, and the leftover folder stays out of git.
        note = repo / "docs/planning/prd.md"
        note.parent.mkdir(parents=True, exist_ok=True)
        note.write_text("mine\n")
        self.kit("setup", repo, "--no-bmad")
        self.assertEqual(list((repo / ".agents/skills").glob("bm*")), [])
        self.assertNotIn("### BMAD in this repository", (repo / "AGENTS.md").read_text())
        self.assertEqual((note.read_text(), (repo / "_bmad/config.toml").read_text()), ("mine\n", config))
        self.assertNotIn("_bmad", self.sh(repo, "git", "status", "--porcelain", "-uall").stdout)
        self.assertIn("khớp với kit", self.kit("doctor", repo).stdout)
        self.kit("setup", repo, "--bmad")
        self.assertIn("khớp với kit", self.kit("doctor", repo).stdout)

        self.kit("uninstall", repo)
        self.assertEqual(json.loads((repo / "skills-lock.json").read_text())["skills"], {})
        self.assertEqual((repo / "DESIGN.md").read_text(), "# Our look\n")

    def test_ui_skills_follow_what_the_repo_uses(self):
        web, plain = self.new_repo("web"), self.new_repo("plain")
        (web / "app").mkdir()
        (web / "app/package.json").write_text('{"dependencies": {"react": "19", "@assistant-ui/react": "0.15"}}')
        self.kit("setup", web, "--ui")
        self.kit("setup", plain)

        def ui_skills(repo):
            names = {n for s in VERSIONS["sources"].values() if s["target"] == "ui" for n in s["skills"]}
            return names & {p.parent.name for p in (repo / ".claude/skills").glob("*/SKILL.md")}

        self.assertEqual(ui_skills(plain), set())
        self.assertNotIn("### Screens and interfaces", (plain / "AGENTS.md").read_text())
        found = ui_skills(web)
        self.assertIn("### Screens and interfaces", (web / "AGENTS.md").read_text())
        self.assertLessEqual({"impeccable", "playwright-cli", "web-design-guidelines", "primitives"}, found)
        self.assertNotIn("shadcn", found)

        # The repository starts using shadcn: doctor notices, a plain setup adds it.
        (web / "app/components.json").write_text("{}")
        self.assertIn("shadcn: chưa cài", self.kit("doctor", web, ok=False).stdout)
        self.kit("setup", web)
        self.assertIn("shadcn", ui_skills(web))

        # A web interface package.json does not show: asking for the pack is enough, and it stays.
        self.kit("setup", plain, "--ui")
        self.kit("setup", plain)
        self.assertEqual(ui_skills(plain), {"impeccable", "playwright-cli", "web-design-guidelines"})
        self.assertIn("### Screens and interfaces", (plain / "AGENTS.md").read_text())
        self.assertIn("khớp với kit", self.kit("doctor", plain).stdout)

    def test_ui_skills_still_have_the_commands_the_workflow_names(self):
        repo = self.new_repo("ui-commands")
        (repo / "package.json").write_text('{"dependencies": {"react": "19"}}')
        self.kit("setup", repo, "--ui")
        impeccable = repo / ".agents/skills/impeccable"
        for name in ("shape", "critique", "audit"):
            self.assertTrue((impeccable / f"reference/{name}.md").is_file(), name)
        self.assertIn("shape never writes code", (impeccable / "reference/shape.md").read_text())

    def test_ux_documents_still_carry_a_status_and_requirement_ids(self):
        folder = self.tmp / "ux"
        self.kit("planning", folder)
        templates = folder / ".agents/skills/bmod-method/doc-templates"
        ux = (templates / "template-ux-epic.md").read_text()
        for token in ("status: draft", "EXPERIENCE.md", "REQ-", "DESIGN.md"):
            self.assertIn(token, ux)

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
