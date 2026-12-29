@AGENTS.md

## Claude Code

- Agents are in `.claude/agents`, skills in `.claude/skills`. Use an agent only when the owner asks for it.
- Hooks ask before risky commands, block secrets, format edited files and run the checks of the edited area. They are set
  up in `.claude/hooks/project.json`. Never work around a hook; explain what it stopped.
- `AGENTS.md` holds the rules for every tool. Add here only what concerns Claude Code.
