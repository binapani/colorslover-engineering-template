"""Run with: python -m unittest discover -s .claude/hooks

The commands below are examples of text for the guard. They are never run.
Temporary folders are left to the operating system; these tests remove none.
"""

import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

import after_edit
import common
import guard
import verify


def decide(command: str) -> str | None:
    with mock.patch.object(guard, "check_commit", return_value=None):
        result = guard.check_command(command)
    return result[0] if result else None


class CommandTests(unittest.TestCase):
    def test_everyday_commands_pass(self):
        for command in (
            "git status --short && git diff",
            'git commit -m "Explain why git push --force is not allowed"',
            "git restore --staged README.md",
            "git checkout -b feature/finance",
            "git branch -d feature/finance",
            "git clean -n",
            "git stash push -m wip",
            "python -m pytest",
            "alembic upgrade head",
            "docker compose up -d",
            "docker compose down",
            "rm notes.txt",
            "npm run format",
        ):
            with self.subTest(command):
                self.assertIsNone(decide(command))

    def test_risky_commands_ask(self):
        for command in (
            "git push",
            "cd backend && git push -f origin main",
            "git -C ../other push --force-with-lease",
            "git reset --hard HEAD~1",
            "git clean -fd",
            "git checkout -- .",
            "git restore README.md",
            "git branch -D old",
            "git commit --amend",
            "echo ok\ngit push",
            "alembic downgrade base",
            "dotnet ef database drop",
            'psql -c "DROP TABLE tasks"',
            'psql -c "delete from tasks"',
            "docker compose down -v",
            "docker volume prune",
            "rm -rf data",
            "rm -f -r data",
            "Remove-Item data -Recurse -Force",
        ):
            with self.subTest(command):
                self.assertEqual(decide(command), "ask")

    def test_bypassing_hooks_is_denied(self):
        for command in ("git commit --no-verify -m x", "git commit -nm x", "git push --no-verify"):
            with self.subTest(command):
                self.assertEqual(decide(command), "deny")


class EditTests(unittest.TestCase):
    def decide(self, path: Path | str, text: str = "") -> str | None:
        result = guard.check_edit(Path(path), text)
        return result[0] if result else None

    def test_project_files_pass(self):
        self.assertIsNone(self.decide(guard.ROOT / "README.md", "JWT_SECRET=\n"))

    def test_other_projects_and_protected_files_ask(self):
        self.assertEqual(self.decide(guard.ROOT.parent / "other/README.md"), "ask")
        self.assertEqual(self.decide("../other/README.md"), "ask")
        self.assertEqual(self.decide(".claude/hooks/project.json"), "ask")

    def test_only_existing_migrations_ask(self):
        root = Path(tempfile.mkdtemp(prefix="hook-test-")).resolve()
        versions = root / "backend/migrations/versions"
        versions.mkdir(parents=True)
        (versions / "old.py").touch()
        with mock.patch.object(guard, "ROOT", root):
            self.assertEqual(self.decide(versions / "old.py"), "ask")
            self.assertIsNone(self.decide(versions / "new.py"))

    def test_secrets_are_denied(self):
        # Built from parts so this file does not contain anything that looks like a secret.
        for secret in (
            "AKIA" + "A1B2" * 4,
            "-----BEGIN RSA " + "PRIVATE KEY-----",
            "ghp_" + "a1B2" * 9,
            "JWT_" + "SECRET=" + "x9" * 20,
        ):
            with self.subTest(secret[:8]):
                self.assertEqual(self.decide(guard.ROOT / "a.txt", f"\n{secret}\n"), "deny")


class CheckTests(unittest.TestCase):
    """after_edit notes the area, and verify runs its checks."""

    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="hook-test-")).resolve()
        (self.root / "app").mkdir()
        self.file = self.root / "app" / "a.py"
        self.file.write_text("x=1")
        self.area = {"name": "app", "path": "app", "suffixes": [".py"], "checks": {}}
        for module in (common, after_edit, verify):
            for name, value in (("ROOT", self.root), ("STATE", self.root / "state")):
                if hasattr(module, name):
                    self.enterContext(mock.patch.object(module, name, value))
        self.enterContext(mock.patch.dict(common.CONFIG, {"areas": [self.area]}))

    def call(self, hook, **event) -> dict | None:
        data = io.TextIOWrapper(io.BytesIO(json.dumps({"session_id": "s", **event}).encode()))
        with mock.patch.object(sys, "stdin", data), redirect_stdout(io.StringIO()) as output:
            hook.main()
        return json.loads(output.getvalue()) if output.getvalue() else None

    def edit(self, path: Path):
        self.call(after_edit, tool_input={"file_path": str(path)})

    def set_check(self, code: str):
        self.area["checks"] = {"Check": [sys.executable, "-c", code]}

    def test_formats_the_file(self):
        code = "import sys; open(sys.argv[1], 'w').write('x = 1')"
        self.area["format"] = [sys.executable, "-c", code, "{file}"]
        self.edit(self.file)
        self.assertEqual(self.file.read_text(), "x = 1")

    def test_passing_checks_are_silent_and_run_once(self):
        self.set_check("open('ran', 'a').write('x')")
        self.edit(self.file)
        self.assertIsNone(self.call(verify))
        self.assertIsNone(self.call(verify))
        self.assertEqual((self.root / "app" / "ran").read_text(), "x")

    def test_failing_checks_block_once_and_are_then_reported(self):
        self.set_check("print('broken'); raise SystemExit(1)")
        self.edit(self.file)
        first = self.call(verify)
        self.assertEqual(first["decision"], "block")
        self.assertIn("broken", first["reason"])
        self.assertIn("app: Check", self.call(verify, stop_hook_active=True)["systemMessage"])

    def test_missing_program_is_a_failure(self):
        self.area["checks"] = {"Check": ["program-that-does-not-exist"]}
        self.edit(self.file)
        self.assertEqual(self.call(verify)["decision"], "block")

    def test_other_files_run_nothing(self):
        self.set_check("raise SystemExit(1)")
        self.edit(self.root / "app" / "notes.txt")
        self.assertIsNone(self.call(verify))


if __name__ == "__main__":
    unittest.main()
