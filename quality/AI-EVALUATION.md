# AI evaluation template

Use this only for products with AI/LLM/agent behaviour.

Define:
- Evaluation dataset with representative, edge, adversarial, and refusal cases.
- Expected answer characteristics or structured rubric.
- Groundedness and citation checks for retrieval-based answers.
- Tool-use correctness and permission-boundary tests for agents.
- Prompt-injection and untrusted-content tests.
- Safety, privacy, and data-leakage checks.
- Model/prompt/version tracking.
- Metrics and thresholds chosen for the product; do not invent universal pass scores.
- Human review process for ambiguous or high-impact cases.
- Regression run before changing model, prompt, retrieval, or tool configuration.
