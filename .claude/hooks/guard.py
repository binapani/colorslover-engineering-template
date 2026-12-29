"""PreToolUse hook: ask before risky commands and edits, block secrets.

It catches mistakes. It is not a sandbox: a determined command can avoid it.
The rules of a product are in project.json.
"""

import fnmatch
import json
import re
import shlex
import subprocess
import sys
from pathlib import Path

from common import CONFIG, ROOT, absolute

Decision = tuple[str, str] | None  # ("ask" | "deny", reason)

# Only patterns that are almost never false alarms.
SECRETS = {
    "private key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "AWS access key": r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b",
    "GitHub token": r"\b(?:gh[pousr]_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{60,})",
    "Anthropic key": r"\bsk-ant-[A-Za-z0-9_-]{20,}",
    "OpenAI key": r"\bsk-(?:proj-)?[A-Za-z0-9_-]{40,}",
    "Google API key": r"\bAIza[0-9A-Za-z_-]{35}\b",
    "Slack token": r"\bxox[abprs]-[A-Za-z0-9-]{10,}",
    # [ \t] instead of \s: an empty value must not match the name on the next line.
    "JWT_SECRET value": r"^[ \t]*JWT_SECRET[ \t]*=[ \t]*['\"]?(?!test-)[A-Za-z0-9_/+-]{32,}",
}
SEPARATORS = set(";&|()\n")
GIT_OPTIONS_WITH_VALUE = {"-C", "-c", "--git-dir", "--work-tree", "--namespace"}


def find_secret(text: str) -> str | None:
    for name, pattern in SECRETS.items():
        if re.search(pattern, text, re.MULTILINE):
            return name
    return None


def git_calls(command: str) -> list[list[str]]:
    """Arguments of each git call. Quoted text, such as a commit message, stays one argument."""
    lexer = shlex.shlex(command.replace("\\\n", " "), posix=True, punctuation_chars=";&|()\n")
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    lexer.commenters = ""
    calls: list[list[str]] = []
    current: list[str] | None = None
    for token in lexer:
        if token and set(token) <= SEPARATORS:
            current = None
        elif current is not None:
            current.append(token)
        elif re.split(r"[/\\]", token)[-1].lower() in ("git", "git.exe"):
            current = []
            calls.append(current)
    return calls


def check_git(args: list[str]) -> Decision:
    while args and args[0].startswith("-"):
        args = args[2:] if args[0] in GIT_OPTIONS_WITH_VALUE else args[1:]
    if not args:
        return None
    action, rest = args[0], args[1:]
    short = "".join(a[1:] for a in rest if re.fullmatch(r"-[A-Za-z]+", a))
    long = {a.split("=")[0] for a in rest if a.startswith("--")}

    # In "-nm text" the n is an option; in "-mn" it belongs to the message.
    skips_hooks = any(re.match(r"-[A-Za-ln-z]*n", a) for a in rest)
    if "--no-verify" in long or (action == "commit" and skips_hooks):
        return "deny", "Git hooks must not be bypassed. See standards/git-and-review.md."
    if action == "push":
        if long & {"--force", "--force-with-lease", "--mirror", "--delete"} or set(short) & set(
            "fd"
        ):
            return "ask", "This rewrites or deletes remote history."
        return "ask", "This publishes commits. Pushing needs explicit approval."
    if (
        (action == "reset" and long & {"--hard", "--merge", "--keep"})
        or (action == "clean" and not (long & {"--dry-run"} or "n" in short))
        or (
            action == "checkout"
            and ("--" in rest or "." in rest or "f" in short or "--force" in long)
        )
        or (action == "switch" and long & {"--discard-changes", "--force"})
        or (action == "restore" and ("--staged" not in long or "--worktree" in long))
        or (action == "stash" and rest[:1] in (["drop"], ["clear"]))
    ):
        return "ask", "This discards work that may not be recoverable."
    if action == "branch" and ("D" in short or long & {"--delete", "--force"}):
        return "ask", "This can delete unmerged commits."
    if action in ("rebase", "filter-branch", "filter-repo") or (
        action == "commit" and "--amend" in long
    ):
        return "ask", "This rewrites history."
    if action == "commit":
        return check_commit()
    return None


def check_commit() -> Decision:
    """Look for secrets in changed and staged files.

    Unstaged files count too, because the same command may stage them.
    """
    listing = subprocess.run(
        ["git", "status", "--porcelain=v1", "-z", "--untracked-files=all", "--no-renames"],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=True,
    ).stdout  # fmt: skip
    for entry in filter(None, listing.split("\0")):
        path = ROOT / entry[3:]
        if path.name == ".env" or (path.name.startswith(".env.") and path.name != ".env.example"):
            return "deny", f"{entry[3:]} holds secrets and must not be committed."
        if not path.is_file() or path.stat().st_size > 1_000_000:
            continue
        found = find_secret(path.read_text(encoding="utf-8", errors="ignore"))
        if found:
            return "deny", f"{entry[3:]} appears to contain a secret ({found}). Remove it first."
    return None


def check_command(command: str) -> Decision:
    try:
        calls = git_calls(command)
    except ValueError:  # Unbalanced quotes, for example in a heredoc.
        calls = [re.split(r"\s+", m) for m in re.findall(r"\bgit\s+([^\n;&|]+)", command)]
    asked: Decision = None
    for args in calls:
        result = check_git(args)
        if result and result[0] == "deny":
            return result
        asked = asked or result
    if asked:
        return asked
    for pattern, reason in CONFIG["risky_commands"].items():
        if re.search(pattern, command, re.IGNORECASE):
            return "ask", reason
    return None


def check_edit(path: Path, new_text: str) -> Decision:
    found = find_secret(new_text)
    if found:
        return "deny", f"The new text appears to contain a secret ({found}). Keep it outside Git."
    path = absolute(path)
    if not path.is_relative_to(ROOT):
        if path.is_relative_to(ROOT.parent):
            return "ask", "This file belongs to another project. Products must stay independent."
        return None
    relative = path.relative_to(ROOT).as_posix()
    if path.exists() and any(
        fnmatch.fnmatchcase(relative, pattern) for pattern in CONFIG["ask_before_editing"]
    ):
        return "ask", "This file is protected in .claude/hooks/project.json."
    return None


def main() -> None:
    sys.stdin.reconfigure(encoding="utf-8")
    event = json.load(sys.stdin)
    data = event["tool_input"]
    if "command" in data:
        result = check_command(data["command"])
    else:
        text = data.get("content") or data.get("new_string") or data.get("new_source") or ""
        result = check_edit(Path(data.get("file_path") or data["notebook_path"]), text)
    if result:
        decision, reason = result
        output = {
            "hookEventName": "PreToolUse",
            "permissionDecision": decision,
            "permissionDecisionReason": reason,
        }
        print(json.dumps({"hookSpecificOutput": output}))


if __name__ == "__main__":
    main()
