"""Check the engineering foundation of this repository.

python scripts/validate_setup.py           structure, agents, skills, workflows, links, versions
python scripts/validate_setup.py --ready   also: is the product described well enough to start?

It does not judge test quality or security.
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = """
AGENTS.md CLAUDE.md CHANGELOG.md CONTRIBUTING.md README.md SECURITY.md VERSION
.claude/settings.json .claude/hooks/project.json
.github/CODEOWNERS .github/PULL_REQUEST_TEMPLATE.md .github/dependabot.yml
.github/workflows/ci.yml .github/workflows/security.yml
.github/workflows/release.yml .github/workflows/deploy.yml
product/PRODUCT.yaml product/PRD.md product/ACCEPTANCE-CRITERIA.md product/IMPLEMENTATION-PLAN.md
quality/QA-STRATEGY.md quality/TEST-PLAN.md quality/SECURITY-CHECKLIST.md
standards/engineering.md standards/git-and-review.md standards/documentation.md
standards/testing-standards.md standards/security.md standards/api.md standards/database.md
standards/operations.md standards/agent-tools.md
""".split()
AGENTS = ("architect", "developer", "qa", "security", "release-manager")
MUST_BE_FILLED = ("product_name", "product_type", "owner", "technology_stack", "data_sensitivity")
IGNORED = {".git", ".venv", "venv", "node_modules", "Library", "bin", "obj", "dist", ".state"}


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def files(root: Path, pattern: str) -> list[Path]:
    return [p for p in root.rglob(pattern) if not IGNORED & set(p.relative_to(root).parts)]


def product_value(root: Path, key: str) -> str:
    match = re.search(rf"^{key}:[ \t]*([^#\n]*)", read(root / "product/PRODUCT.yaml"), re.MULTILINE)
    return match[1].strip().strip("\"'").strip() if match else ""


def check_header(root: Path, path: Path, name: str) -> list[str]:
    where = path.relative_to(root).as_posix()
    header = re.match(r"---\n(.*?)\n---\n", read(path), re.DOTALL)
    if not header:
        return [f"{where}: no header, so Claude Code does not load it"]
    problems = []
    if not re.search(rf"^name: {re.escape(name)}$", header[1], re.MULTILINE):
        problems.append(f"{where}: name must be '{name}'")
    if not re.search(r"^description: \S", header[1], re.MULTILINE):
        problems.append(f"{where}: description is missing")
    return problems


def check_harness(root: Path) -> list[str]:
    problems = []
    for name in AGENTS:
        if not (root / f".claude/agents/{name}.md").is_file():
            problems.append(f".claude/agents/{name}.md is missing")
    for path in sorted((root / ".claude/agents").glob("*.md")):
        problems += check_header(root, path, path.stem)
    for path in sorted((root / ".claude/skills").glob("*/SKILL.md")):
        problems += check_header(root, path, path.parent.name)
    if "@AGENTS.md" not in read(root / "CLAUDE.md"):
        problems.append("CLAUDE.md does not import AGENTS.md")
    settings = json.loads(read(root / ".claude/settings.json"))
    json.loads(read(root / ".claude/hooks/project.json"))
    for script in re.findall(r"\$\{CLAUDE_PROJECT_DIR\}/([^\"]+)", json.dumps(settings)):
        if not (root / script).is_file():
            problems.append(f".claude/settings.json: {script} does not exist")
    return problems


def check_workflows(root: Path) -> list[str]:
    problems = []
    paths = [*(root / ".github/workflows").glob("*.yml"), *(root / "technology").rglob("*.yml")]
    for path in sorted(paths):
        where, text = path.relative_to(root).as_posix(), read(path)
        for action in re.findall(r"uses:\s*(\S+)", text):
            if not action.startswith("./") and not re.search(r"@[0-9a-f]{40}$", action):
                problems.append(f"{where}: {action} is not fixed to a full commit ID")
        if not re.search(r"^permissions:", text, re.MULTILINE):
            problems.append(f"{where}: permissions are not limited")
    return problems


def check_product_ci(root: Path) -> list[str]:
    """Without this, a product whose code is never tested would show a green check."""
    if list((root / ".github/workflows").glob("ci-*.yml")) or product_value(root, "ci_exception"):
        return []
    return [
        "No workflow tests this product. Add .github/workflows/ci-<technology>.yml, or explain "
        "in ci_exception of product/PRODUCT.yaml how it is tested"
    ]


def check_links(root: Path) -> list[str]:
    problems = []
    for path in files(root, "*.md"):
        text = re.sub(r"```.*?```", "", read(path), flags=re.DOTALL)
        for target in re.findall(r"\]\(([^)\s]+)\)", text):
            target = target.split("#")[0]
            outside = "://" in target or target.startswith("mailto:")
            if target and not outside and not (path.parent / target).exists():
                problems.append(f"{path.relative_to(root).as_posix()}: no file at {target}")
    return problems


def check_versions(root: Path) -> list[str]:
    version = read(root / "VERSION").strip()
    problems = []
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        problems.append(f"VERSION: '{version}' is not like 1.2.3")
    if not re.search(rf"^## {re.escape(version)}\b", read(root / "CHANGELOG.md"), re.MULTILINE):
        problems.append(f"CHANGELOG.md has no section for {version}")
    manifest = root / "TEMPLATE-MANIFEST.json"
    if manifest.is_file():
        if json.loads(read(manifest))["version"] != version:
            problems.append("TEMPLATE-MANIFEST.json and VERSION differ")
        if product_value(root, "template_version") != version:
            problems.append("product/PRODUCT.yaml: template_version and VERSION differ")
    return problems


def check_ready(root: Path) -> list[str]:
    problems = []
    for key in MUST_BE_FILLED:
        if product_value(root, key) in ("", "[]", "to-be-assessed"):
            problems.append(f"product/PRODUCT.yaml: {key} is empty")
    for path in sorted((root / "product").glob("*.md")):
        count = len(re.findall(r"\[[A-Z][^\]]*\](?!\()", read(path)))
        if count:
            problems.append(f"{path.relative_to(root).as_posix()}: {count} placeholders left")
    if not json.loads(read(root / ".claude/hooks/project.json"))["areas"]:
        problems.append(".claude/hooks/project.json: no areas, so no automatic checks")
    return problems


def validate(root: Path, ready: bool = False) -> list[str]:
    missing = [f"{name} is missing" for name in REQUIRED if not (root / name).is_file()]
    if missing:
        return missing
    problems = check_harness(root) + check_workflows(root) + check_links(root)
    problems += check_versions(root)
    if not (root / "TEMPLATE-MANIFEST.json").is_file():
        problems += check_product_ci(root)
    return problems + (check_ready(root) if ready else [])


def main() -> int:
    ready = "--ready" in sys.argv[1:]
    problems = validate(ROOT, ready)
    if problems:
        print(f"Foundation check: {len(problems)} problem(s)")
        print("\n".join(f" - {problem}" for problem in problems))
        return 1
    print("Foundation check: PASS")
    print("Not checked: test quality, security and the settings on GitHub.")
    if not ready:
        print("Use --ready to check that the product is described before coding starts.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
