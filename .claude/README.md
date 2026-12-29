# Claude Code harness

| Folder | Content |
|---|---|
| `agents/` | Five roles. `security` and `release-manager` only report; `architect` writes documents; `qa` writes tests |
| `skills/` | Three procedures. Claude chooses them by their description, or you type `/repository-audit` |
| `hooks/` | Automatic safety and quality checks: [how they work](hooks/README.md) |
| `settings.json` | Files that stay closed, and the hooks |

The rules for all tools are in [AGENTS.md](../AGENTS.md); `CLAUDE.md` imports them.

An agent or skill needs a header with `name` and `description`, otherwise Claude Code ignores it. Before adding one,
check that no existing one covers it. Add a skill for a procedure that is specific to the product, not for general
knowledge. Personal settings go into `settings.local.json`, which stays out of Git.
