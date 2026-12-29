# QA strategy template

## Quality objectives
Define correctness, reliability, security, privacy, accessibility, compatibility, performance, and usability targets relevant to the product.

## Test levels
- Unit: isolated business logic and components.
- Integration: database, service, API, and external integration boundaries.
- End-to-end: critical user journeys.
- Exploratory/manual: usability and complex workflows.
- Security: threat-driven checks and dependency/configuration review.
- Performance: only where measurable requirements exist.
- AI evaluation: correctness, groundedness, safety, robustness, latency, and cost for AI features.

## Entry criteria
Approved requirements, stable test environment, test data, and buildable code.

## Exit criteria
The [Definition of done](../AGENTS.md#definition-of-done) and the
[release gates](../standards/testing-standards.md#4-severity-and-release-gates) are met.

## Evidence
Record commit/build identifier, environment, command or test case, result, timestamp, and defect links.
