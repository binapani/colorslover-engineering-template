"""Look for known weaknesses in the packages of this repository.

Works for Python (requirements*.txt, uv.lock), npm (package-lock.json) and .NET (*.csproj).
Needs internet access, and pipx, npm or dotnet for the kinds that are present.
"""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IGNORED = {".git", ".venv", "venv", "node_modules", "Library", "bin", "obj", "dist"}
PIP_AUDIT = ["pipx", "run", "pip-audit==2.10.1"]
UV = ["pipx", "run", "uv==0.14.0"]


def find(root: Path, pattern: str) -> list[Path]:
    found = root.rglob(pattern)
    return sorted(p for p in found if not IGNORED & set(p.relative_to(root).parts))


def run(command: list[str], folder: Path) -> tuple[bool, str]:
    program = shutil.which(command[0])
    if not program:
        return False, f"{command[0]} is not installed"
    result = subprocess.run(
        [program, *command[1:]],
        cwd=folder, capture_output=True, text=True, encoding="utf-8", errors="replace", check=False,
    )  # fmt: skip
    return result.returncode == 0, (result.stdout + result.stderr).strip()


def audit_requirements(path: Path) -> tuple[bool, str]:
    return run([*PIP_AUDIT, "-r", path.name], path.parent)


def audit_uv(path: Path) -> tuple[bool, str]:
    with tempfile.TemporaryDirectory() as folder:
        exported = str(Path(folder) / "requirements.txt")
        command = ["export", "--frozen", "--no-emit-project", "--all-groups", "-o", exported]
        ok, output = run([*UV, *command], path.parent)
        return run([*PIP_AUDIT, "-r", exported], path.parent) if ok else (ok, output)


def audit_npm(path: Path) -> tuple[bool, str]:
    return run(["npm", "audit", "--audit-level=high"], path.parent)


def audit_dotnet(path: Path) -> tuple[bool, str]:
    ok, output = run(["dotnet", "restore", path.name], path.parent)
    if not ok:
        return ok, output
    ok, output = run(
        ["dotnet", "list", path.name, "package", "--vulnerable", "--include-transitive"],
        path.parent,
    )
    # This command also succeeds when it finds weaknesses, and lists them as "> name".
    return ok and not any(line.strip().startswith(">") for line in output.splitlines()), output


KINDS = {
    "requirements*.txt": audit_requirements,
    "uv.lock": audit_uv,
    "package-lock.json": audit_npm,
    "*.csproj": audit_dotnet,
}


def main() -> int:
    found = [(audit, path) for pattern, audit in KINDS.items() for path in find(ROOT, pattern)]
    if not found:
        print("No Python, npm or .NET packages found. Unity packages are not covered.")
        return 0
    failed = 0
    for audit, path in found:
        ok, output = audit(path)
        failed += not ok
        print(f"{'OK' if ok else 'PROBLEM'}: {path.relative_to(ROOT).as_posix()}")
        if not ok:
            print(output)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
