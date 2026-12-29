# Security policy

## Report a problem

Do not open a public issue for a security problem. Tell the product owner directly, or use GitHub's
private vulnerability reporting when it is switched on for the repository.

Say what is affected, how to reproduce it and what an attacker could do. Never include a real secret,
password or personal data.

## If a secret was exposed

A secret that reached Git, a log, a chat or a screenshot counts as public, even if it was removed.

1. Tell the product owner at once. Only the owner approves replacing a secret.
2. Replace the secret at its source, and make the old one invalid.
3. Look for use of the old secret since the exposure.
4. Remove it from the current files. Rewriting Git history needs separate approval.
5. Record what happened with the [incident template](docs/templates/INCIDENT.md).

A lost or exposed Android upload key is handled in Google Play Console. Do not create a new key first.

## If something is wrong in production

| Step | What to do |
|---|---|
| 1. Assess | Give it a severity from [Severity](standards/testing-standards.md#4-severity-and-release-gates) |
| 2. Limit | Stop the damage: roll back, switch the function off, or block access |
| 3. Preserve | Keep logs and evidence before changing anything else |
| 4. Repair | Correct the cause and add a test that fails without the correction |
| 5. Inform | The owner decides who must be told, including legal duties when personal data is affected |
| 6. Learn | Complete the incident record within a week |

The rules for building secure products are in [Security standards](standards/security.md).
