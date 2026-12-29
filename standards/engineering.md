# Engineering standards

- Prefer simple, modular, maintainable designs over premature abstraction.
- Follow the language/framework's established conventions and supported versions.
- Validate all untrusted input at system boundaries.
- Enforce authorization on the server, not only in the UI.
- Keep secrets in approved secret stores/environment injection; never in source control.
- Use structured, privacy-conscious logging; do not log credentials or sensitive payloads.
- Make data migrations explicit, reviewed, reversible where feasible, and tested against representative data.
- Pin or constrain dependencies and review security advisories.
- Document meaningful architectural decisions and trade-offs.
- Ensure accessibility and responsive behaviour for user-facing interfaces.
