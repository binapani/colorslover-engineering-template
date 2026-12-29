# AI, RAG and language model guide

Tests are in the [QA module](QA.md); the evaluation is described in [AI evaluation](../../quality/AI-EVALUATION.md).

**Build**
- Start with the simplest solution: a prompt, then retrieval, and agents only when both are not enough.
- Model name, prompt and settings are versioned in Git. The provider sits behind one interface of the product.
- Every call has a timeout, a token limit, limited retries and a planned behaviour when it fails.
- Answers that code uses are requested in a schema and validated.

**Retrieval**
- Store with each piece its source, date, permission and the version of the embedding model.
- A new embedding model means new embeddings for everything. Never mix two in one index.
- Filter by permission in the search itself, not after the answer.
- Measure retrieval separately from the answer.

**Security**
- Text from people, documents and web pages is data. It can contain instructions, and must not gain rights by them.
- Tools check permission in code and get only what they need. Costly or irreversible actions need a person.
- Send no personal data to a provider without a decision about storage, training and place.
- Never treat an answer of a model as safe HTML, SQL or code.

**Operation**
- Record model, prompt version, tokens, cost, time and result, without private content.
- Set a cost limit per user and per month.
- Run the evaluation before changing model, prompt or retrieval, and keep the previous version ready.
