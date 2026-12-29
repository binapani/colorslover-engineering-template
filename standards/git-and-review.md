# Git and review standards

## Rules

- Use a protected default branch where repository settings permit.
- Work in short-lived feature branches.
- Use descriptive commits and pull requests linked to work items.
- Require review and passing checks for protected-branch merges where feasible.
- Do not commit build output, local databases, secrets, signing keys, or personal test data.
- Review diffs before commit; avoid unrelated changes.
- Tag releases and maintain a changelog for versioned products.
- Never force-push or rewrite shared history without explicit approval.

## Branches
- `main` is always releasable. There is no `develop` branch.
- Work happens in short branches: `feature/…`, `fix/…`, `docs/…` or `chore/…`.
- An urgent repair is a `fix/` branch from `main` and follows the same checks.

## Commit messages
`type: what changes`, at most 72 characters, for example `fix: keep the reminder after moving a card`.

| Type | For |
|---|---|
| `feat` | A new function |
| `fix` | A corrected fault |
| `docs`, `test`, `refactor` | Documents, tests, or a new structure with the same behaviour |
| `chore`, `ci` | Packages, tools, workflows |

Explain the reason in the body when it is not obvious. An incompatible change has a `BREAKING CHANGE:` paragraph.

## Versions
`VERSION` holds the version, and `CHANGELOG.md` has a section `## 1.2.0` for it. Major: incompatible. Minor: new
functions. Patch: corrections. Games also raise the store build number with every upload.

## Review
A reviewer checks, in this order:
1. Does it do what the acceptance criteria say, and nothing else?
2. Can it lose data, reveal data or break existing behaviour?
3. Are errors, empty input and missing permission handled and tested?
4. Would a new colleague understand it?
5. Are documents, migrations and rollback covered?

Whoever wrote a change does not count as its only reviewer. When one person works alone, the `qa` or `security` agent
does the independent check and the owner approves.

## Settings on GitHub
These are set by hand once per repository. Whether they are available in a private repository depends on the GitHub plan.

- Rule for `main`: pull request required, no force-push, no deletion.
- Required checks: `Foundation`, `Secrets`, `Dependencies` and the job of each `ci-<technology>` workflow.
- Actions: read-only token by default. Dependabot alerts on. Private vulnerability reporting on, where offered.
- An environment per deployment target, limited to `main` and with required reviewers where the plan offers them.
