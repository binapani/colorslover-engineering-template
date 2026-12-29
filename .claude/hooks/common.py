"""Shared by the hooks: the project folder and its configuration in project.json."""

import json
import os
import shutil
from pathlib import Path

ROOT = Path(os.environ.get("CLAUDE_PROJECT_DIR") or Path(__file__).resolve().parents[2]).resolve()
STATE = ROOT / ".claude" / ".state"
CONFIG = json.loads((Path(__file__).parent / "project.json").read_text(encoding="utf-8"))


def absolute(path: str | Path) -> Path:
    path = Path(path)
    return (path if path.is_absolute() else ROOT / path).resolve()


def area_folder(area: dict) -> Path:
    return (ROOT / area["path"]).resolve()


def find_area(path: Path) -> dict | None:
    """The most specific area that contains the file and handles its type."""
    matches = [
        area
        for area in CONFIG["areas"]
        if path.is_relative_to(area_folder(area)) and path.suffix in area["suffixes"]
    ]
    return max(matches, key=lambda area: len(area_folder(area).parts), default=None)


def prepare(command: list[str], folder: Path, file: Path | None = None) -> list[str]:
    """Fill in {venv} and {file}, and find the program, also npx.cmd on Windows."""
    windows = folder / ".venv" / "Scripts"
    venv = str(windows if windows.exists() else folder / ".venv" / "bin")
    parts = [part.replace("{venv}", venv).replace("{file}", str(file)) for part in command]
    return [shutil.which(parts[0]) or parts[0], *parts[1:]]
