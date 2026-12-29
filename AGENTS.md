# Agent operating contract

This is the main instruction file for every person and AI agent in this repository.

## Read before you start

| Task | Read |
|---|---|
| Any change | `product/PRD.md`, `product/ACCEPTANCE-CRITERIA.md`, [Engineering](standards/engineering.md) |
| API or database | [API](standards/api.md), [Database](standards/database.md) |
| Sign-in, personal data, secrets, workflows | [Security](standards/security.md) |
| Writing or reviewing tests | [Testing](standards/testing-standards.md) and the test plan of the product |
| Branch, commit, pull request | [Git and review](standards/git-and-review.md) |
| Release, deployment, operation | [Operations](standards/operations.md) |
| A technology | `technology/<name>/GUIDE.md` and `QA.md` |
| Playwright, Context7, Graphify or another tool | [Agent tools](standards/agent-tools.md) |

## Shared rules
- Read the product PRD, architecture, acceptance criteria, and relevant standards before making changes.
- Inspect the existing repository before proposing edits. Preserve established conventions and working behaviour.
- Do not invent requirements, test results, deployment status, or external-system state.
- Make the smallest coherent change and explain affected files, risks, and verification.
- Never expose secrets. Do not commit credentials, private keys, tokens, personal data, or production data.
- Do not perform destructive database, infrastructure, Git, or release actions without explicit approval.
- Never delete files or data, commit, push, deploy or publish unless the product owner asked for it.
- If requirements conflict or are incomplete, record the ambiguity and ask for a decision rather than guessing.
- Keep tests, documentation, and implementation aligned.

## Working together
- One agent works on one task. Use a second one only for an independent check or for work that does not touch the same files.
- Order: `architect` plans, the owner approves, `developer` builds, `qa` and `security` check, `release-manager` prepares.
- A handover names the goal, the files, the decisions already made, and what was and was not tested.
- Progress of longer work is kept in `product/IMPLEMENTATION-PLAN.md`, so that a new session can continue.
- Lasting facts belong in the repository, not only in the memory of an agent.

## Definition of ready
- Problem and user outcome are clear.
- Scope and non-goals are recorded.
- Acceptance criteria are testable.
- Architecture and data impact are understood.
- QA and security implications are identified.
- Dependencies and risks are recorded.

## Definition of done
This is the only definition. Other documents refer to it.
- Acceptance criteria are met.
- Relevant automated tests pass, or failures are explicitly documented.
- Regression impact is assessed.
- Security and privacy checks are completed where applicable.
- Documentation and release notes are updated.
- No unresolved critical/high severity issue is silently accepted.
- A human approves release or production-impacting actions.
