# Hooks

| Hook | When | What it does |
|---|---|---|
| `guard.py` | Before a command or edit | Asks before pushing, discarding work, deleting data or folders, and editing protected files or other projects. Refuses secrets and `--no-verify`. If it cannot run, the action is blocked |
| `after_edit.py` | After an edit | Formats the file and notes its area |
| `verify.py` | Before Claude finishes | Runs the checks of the edited areas. A failure goes back to Claude once; after that you are told |

The hooks need `python` on the path. They catch mistakes and are not a sandbox.

## Set up a product

Only `project.json` changes. An area without `format` is not formatted. `{venv}` is the program folder of `.venv` in the
area, and `{file}` is the edited file.

```json
"areas": [
  {
    "name": "backend",
    "path": "backend",
    "suffixes": [".py"],
    "format": ["{venv}/ruff", "format", "{file}"],
    "checks": {
      "Ruff": ["{venv}/ruff", "check", "."],
      "Tests": ["{venv}/python", "-m", "pytest"]
    }
  },
  {
    "name": "web",
    "path": "web",
    "suffixes": [".ts", ".html", ".scss"],
    "format": ["npx", "prettier", "--write", "{file}"],
    "checks": { "Tests": ["npx", "ng", "test", "--watch=false"] }
  }
]
```

All checks together have 150 seconds. Slower ones, such as browser tests, belong in the workflows.

Test the hooks with `python -m unittest discover -s .claude/hooks`.

If a hook is wrong, correct its rule in `project.json` with the approval of the owner. Do not switch it off.
