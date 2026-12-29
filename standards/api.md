# API standards

For HTTP APIs. A product may decide otherwise in a decision record.

- Addresses are below a version, `/api/v1`, with plural nouns. An action that is no plain change is a verb at the end,
  with `POST`: `/orders/{id}/cancel`.
- `GET` never changes anything. `PATCH` changes only the fields that are sent.
- Unknown fields are refused, so that a misspelling is noticed.
- Lists always come in pages, with a maximum size and a fixed order.
- Creating or paying accepts an `Idempotency-Key`, so that a repeated request does nothing twice.
- Records that several people or devices edit have a `version`. A change of an old version gives 409.
- Search texts and personal data do not go into an address, because servers log addresses.

| Status | When |
|---|---|
| 400 or 422 | The content is wrong |
| 401 | Not signed in |
| 403 | Signed in, but this kind of action is not allowed |
| 404 | Not there, or it belongs to somebody else |
| 409 | It does not fit the present state |
| 429 | Too many requests |
| 500, 503 | Our fault, or a part cannot be reached |

- Every error has a fixed `code` and a readable `detail`, without internal details.
- Inside a version, only add. Removing, renaming or stricter rules need a plan for all clients and approval.
- Calls to other services have a timeout, a limited number of retries, and a defined behaviour when they fail.
- The contract is generated from the code (OpenAPI), and a test notices unintended changes.
