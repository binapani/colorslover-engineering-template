"""Run with: python -m unittest discover -s tests

Temporary folders are left to the operating system; these tests remove none.
"""

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import audit_dependencies
import new_product
import validate_setup


def create(target: Path, *arguments: str) -> str:
    with contextlib.redirect_stdout(io.StringIO()) as output:
        new_product.main([str(target), *arguments])
    return output.getvalue()


class ProductTests(unittest.TestCase):
    def setUp(self):
        self.target = Path(tempfile.mkdtemp(prefix="template-test-")).resolve() / "my-product"

    def change(self, name: str, old: str, new: str):
        path = self.target / name
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new), encoding="utf-8")

    def assert_problem(self, text: str, ready: bool = False):
        problems = validate_setup.validate(self.target, ready)
        self.assertTrue(any(text in problem for problem in problems), problems)

    def test_every_module_gives_a_valid_product(self):
        for module in new_product.modules():
            with self.subTest(module):
                target = self.target / module
                create(target, "--modules", module)
                problems = validate_setup.validate(target)
                if (new_product.TEMPLATE / f"technology/{module}/ci.yml").exists():
                    self.assertTrue((target / f".github/workflows/ci-{module}.yml").exists())
                    self.assertFalse((target / f"technology/{module}/ci.yml").exists())
                    self.assertEqual(problems, [])
                else:
                    self.assertEqual(len(problems), 1, problems)
                    self.assertIn("No workflow tests this product", problems[0])

    def test_only_chosen_modules_are_copied(self):
        create(self.target, "--modules", "angular", "postgresql")
        folders = {p.name for p in (self.target / "technology").iterdir() if p.is_dir()}
        self.assertEqual(folders, {"angular", "postgresql"})
        for name in ("TEMPLATE-MANIFEST.json", "LICENSE"):
            self.assertFalse((self.target / name).exists(), name)
        text = (self.target / "product/PRODUCT.yaml").read_text(encoding="utf-8")
        self.assertIn('product_name: "my-product"', text)
        self.assertIn("selected_modules: [angular, postgresql]", text)

    def test_existing_files_stay_unchanged(self):
        self.target.mkdir()
        (self.target / "AGENTS.md").write_text("mine")
        output = create(self.target, "--modules", "angular")
        self.assertEqual((self.target / "AGENTS.md").read_text(), "mine")
        self.assertIn(" - AGENTS.md", output)

    def test_dry_run_and_compare_change_nothing(self):
        create(self.target, "--modules", "angular", "--dry-run")
        self.assertFalse(self.target.exists())
        create(self.target, "--modules", "angular")
        self.change("SECURITY.md", "# Security policy", "# Our policy")
        before = {p: p.read_bytes() for p in self.target.rglob("*") if p.is_file()}
        output = create(self.target, "--compare")
        self.assertIn(" - SECURITY.md", output)
        self.assertIn("Missing: 0", output)
        after = {p: p.read_bytes() for p in self.target.rglob("*") if p.is_file()}
        self.assertEqual(before, after)

    def test_the_template_itself_is_refused(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            new_product.main([str(new_product.TEMPLATE / "x"), "--modules", "angular"])

    def test_faults_are_found(self):
        create(self.target, "--modules", "angular")
        self.assertEqual(validate_setup.validate(self.target), [])
        self.assert_problem("owner is empty", ready=True)
        self.assert_problem("placeholders left", ready=True)
        self.assert_problem("no areas", ready=True)
        self.change(".claude/agents/qa.md", "name: qa", "name: tester")
        self.assert_problem("name must be 'qa'")
        self.change("CLAUDE.md", "@AGENTS.md", "")
        self.assert_problem("does not import")
        self.change("SECURITY.md", "standards/security.md", "standards/none.md")
        self.assert_problem("no file at standards/none.md")
        self.change("CHANGELOG.md", "0.1.0", "0.0.9")
        self.assert_problem("no section for 0.1.0")
        workflow = self.target / ".github/workflows/ci-angular.yml"
        workflow.write_text("jobs:\n  a:\n    steps:\n      - uses: actions/checkout@v7\n")
        self.assert_problem("not fixed to a full commit ID")
        self.assert_problem("permissions are not limited")
        workflow.rename(self.target / "elsewhere.yml")
        self.assert_problem("No workflow tests this product")
        self.change("product/PRODUCT.yaml", 'ci_exception: ""', 'ci_exception: "By hand"')
        self.assertEqual(validate_setup.check_product_ci(self.target), [])


class AuditTests(unittest.TestCase):
    def test_vulnerable_dotnet_package_fails_although_the_command_succeeds(self):
        for output, expected in (("no vulnerable packages", True), ("   > Bad.Package 1.0", False)):
            with mock.patch.object(audit_dependencies, "run", return_value=(True, output)):
                self.assertEqual(audit_dependencies.audit_dotnet(Path("a.csproj"))[0], expected)

    def test_missing_program_is_a_failure(self):
        self.assertFalse(audit_dependencies.run(["program-that-does-not-exist"], Path())[0])


if __name__ == "__main__":
    unittest.main()
