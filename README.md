# Colorslover Engineering Template

**Version:** see [VERSION](VERSION)

The shared engineering foundation for Colorslover products: rules, AI agents, hooks, workflows, tests and document
templates. It is not an application and does not decide the architecture of a product.

## Principles

1. Requirements, acceptance criteria and tests come before code.
2. Shared rules are reused; technology modules are chosen when a product needs them.
3. A check that is not set up fails. It never looks as if it had passed.
4. A person approves scope, production, deletion of data, secrets and publication.
5. Products stay independent and take over updates deliberately.

## Contents

| Place | Content |
|---|---|
| [AGENTS.md](AGENTS.md), [CLAUDE.md](CLAUDE.md) | Rules for every agent; start here |
| [.claude/](.claude/README.md) | Agents, skills, hooks and settings for Claude Code |
| `.github/` | Workflows that run in every repository, forms for issues and pull requests, Dependabot, owners |
| [standards/](standards/engineering.md) | Engineering, API, database, security, testing, Git, operations, documents, agent tools |
| [technology/](technology/README.md) | Guide, test list and workflow (`ci.yml`) for Angular, FastAPI, .NET, PostgreSQL, Unity and AI |
| `product/`, `quality/`, `docs/templates/` | Documents to fill in |
| `scripts/` | Set up a product, check the foundation, check packages |

## Use it

- New or existing product, updates and troubleshooting: [Adoption](docs/ADOPTION.md)
- Release, deployment and rollback: [Operations](standards/operations.md)

## Work on the template

Needs Python 3.11 or newer and nothing else.

```text
python scripts/validate_setup.py
python -m unittest discover -s .claude/hooks
python -m unittest discover -s tests
```

## What it does not do

It creates no GitHub repository, accounts, cloud resources or GitHub settings. **Deploy** fails until a product writes
its own deployment step. The workflows per technology are starting points for the folders of each product.

## License

[MIT](LICENSE): free to use, change and share when the copyright notice is kept. The name and logo of Colorslover are
not part of it. A product made with this template chooses its own license; `new_product.py` does not copy this one.

If you use it outside Colorslover, change the reviewer in `.github/CODEOWNERS` and the name in the documents.

## Versions

Semantic versions: major for incompatible changes of structure or rules, minor for additions, patch for corrections.
