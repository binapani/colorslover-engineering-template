"""Stop hook: run the checks of the areas that were edited, before Claude finishes.

Nothing runs when no file of an area was edited. After one failed round Claude may stop, so it can
never loop, but the person is told that the checks still fail.
"""

import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from common import CONFIG, STATE, area_folder, prepare

TIMEOUT = 150


def run(name: str, command: list[str], folder: Path) -> str | None:
    """Return a failure message, or None when the check passed."""
    try:
        process = subprocess.Popen(
            prepare(command, folder), cwd=folder, stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8",
            errors="replace", env={**os.environ, "NO_COLOR": "1", "CI": "1"},
        )  # fmt: skip
    except OSError as problem:
        return f"{name} failed: could not start ({problem})"
    try:
        output, _ = process.communicate(timeout=TIMEOUT)
    except subprocess.TimeoutExpired:
        if os.name == "nt":  # Also ends the test workers this process started.
            subprocess.run(
                ["taskkill", "/T", "/F", "/PID", str(process.pid)], capture_output=True, check=False
            )
        else:
            process.kill()
        return f"{name} failed: no result after {TIMEOUT} seconds"
    return f"{name} failed:\n{output[-3000:]}" if process.returncode else None


def main() -> None:
    sys.stdin.reconfigure(encoding="utf-8")
    event = json.load(sys.stdin)
    edited = [
        (area, marker)
        for area in CONFIG["areas"]
        if (marker := STATE / f"{event['session_id']}.{area['name']}").exists()
    ]
    checks = [
        (f"{area['name']}: {name}", command, area_folder(area))
        for area, _ in edited
        for name, command in area["checks"].items()
    ]
    if not checks:
        return
    with ThreadPoolExecutor() as pool:
        failures = [f for f in pool.map(lambda check: run(*check), checks) if f]

    if not failures:
        for _, marker in edited:
            marker.unlink(missing_ok=True)
    elif not event.get("stop_hook_active"):
        reason = "Automatic checks failed. Fix the cause, not the check.\n\n"
        print(json.dumps({"decision": "block", "reason": reason + "\n\n".join(failures)}))
    else:
        names = ", ".join(f.split(" failed")[0] for f in failures)
        print(json.dumps({"systemMessage": f"Checks still fail: {names}"}))


if __name__ == "__main__":
    main()
