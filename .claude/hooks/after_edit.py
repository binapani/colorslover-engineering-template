"""PostToolUse hook: format the edited file and note which area needs its checks."""

import json
import subprocess
import sys

from common import STATE, absolute, area_folder, find_area, prepare


def main() -> None:
    sys.stdin.reconfigure(encoding="utf-8")
    event = json.load(sys.stdin)
    path = absolute(event["tool_input"]["file_path"])
    area = find_area(path)
    if area is None:
        return

    STATE.mkdir(parents=True, exist_ok=True)
    (STATE / f"{event['session_id']}.{area['name']}").touch()
    if area.get("format") and path.exists():
        folder = area_folder(area)
        try:
            result = subprocess.run(
                prepare(area["format"], folder, path),
                cwd=folder, capture_output=True, text=True, encoding="utf-8", check=False,
            )  # fmt: skip
            error = result.stderr[-1500:] if result.returncode else ""
        except OSError as problem:
            error = str(problem)
        if error:
            # Exit code 2 shows this to Claude. The edit itself has already happened.
            print(f"Could not format {path.name}:\n{error}", file=sys.stderr)
            sys.exit(2)


if __name__ == "__main__":
    main()
