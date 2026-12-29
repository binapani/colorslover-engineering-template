# Security standards

Incidents are handled in [SECURITY.md](../SECURITY.md); the review list is the
[security checklist](../quality/SECURITY-CHECKLIST.md).

## Sign-in and access
- Prefer an established identity provider. If a product stores passwords, it uses a slow, salted password hash.
- Check signature, issuer, audience and expiry of every token. Access tokens live briefly; sessions can be ended.
- Check permission and ownership on the server for every read and write. A hidden button is not protection.
- A record of somebody else gives the same answer as a missing one. A test proves it for every address.
- Development sign-in must be impossible in production, with a test.

## Input
- Validate type, length and allowed values at the border. Limit the size of requests and uploads.
- Use parameters for database queries, never joined text. Show text of people as text, never as HTML.
- Limit the number of requests to sign-in, costly and public addresses.

## Secrets
- Secrets come from the environment or a secret store, never from Git, web code, logs or chats.
- `.env.example` holds only names and harmless values.
- Workflows use the shortest-lived credentials possible: sign-in by OIDC to the cloud instead of stored keys.
- Signing keys exist outside the repository, with a tested backup and a known owner.

## Data
- Collect only what is needed. Write down what, why and for how long.
- Encrypt connections. Protect backups like the data itself.
- Plan export and deletion before a public launch.

## Logs
- **Allowed:** time, address without parameters, status, duration, request ID, kind of error.
- **Never:** passwords, tokens, headers, bodies, private content, email addresses.
- Important actions leave an audit record: who, what kind of action, which record, when.

## Packages and workflows
- Fixed versions with a lock file. A new package needs a reason, and a look at its maintainer and license.
- Actions are fixed to a full commit ID. `validate_setup.py` checks this and Dependabot proposes updates.
- Workflow permissions are read-only, and a job gets more only when it needs it.
- Never put `${{ inputs… }}` or text from an issue or pull request directly into a command. Use an environment variable.

## Release integrity
- Build releases from a tagged commit. Publish checksums for files that people download.
- Android releases are signed with the upload key of the product, and never with a debug key.
