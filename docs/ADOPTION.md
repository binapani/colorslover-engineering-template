# Use the foundation in a product

## Start
From the folder of this template:

```text
python scripts/new_product.py ../my-product --modules angular fastapi postgresql --dry-run
python scripts/new_product.py ../my-product --modules angular fastapi postgresql
```

Nothing is overwritten or deleted. In an existing product, files that differ are listed and you merge them by hand.
Existing instructions, agents and hooks of a product come first.

Then, in the product:
1. Fill in `product/PRODUCT.yaml`, `PRD.md` and `ACCEPTANCE-CRITERIA.md`.
2. Describe the code folders in `.claude/hooks/project.json`; see `.claude/hooks/README.md`.
3. Adjust folders, versions and settings in `.github/workflows/ci-<technology>.yml`.
4. Add the packages to `.github/dependabot.yml` and check the name in `.github/CODEOWNERS`.
5. Run `python scripts/validate_setup.py --ready` and close the gaps.
6. Set the [GitHub settings](../standards/git-and-review.md#settings-on-github) by hand.

## Update
Each product keeps its `template_version` in `product/PRODUCT.yaml`.

1. Read the changelog of the template since that version.
2. Compare: `python scripts/new_product.py ../my-product --compare`
3. Copy what is useful. Keep deliberate differences of the product.
4. Run the check and the tests, then set the new `template_version`.

## Troubleshooting

| Problem | Cause and solution |
|---|---|
| Every command of Claude is blocked | `python` is not on the path, or `project.json` is not valid JSON |
| An agent or skill does not appear | Its header is missing; run `validate_setup.py` |
| "No workflow tests this product" | Add a `ci-<technology>.yml`, or explain the exception in `PRODUCT.yaml` |
| Gitleaks reports a secret | Follow `SECURITY.md`. A proven false alarm goes into `.gitleaksignore`, with approval |
| **Release** says a check is missing | Both CI and **Security** must have finished on this commit of `main` |
| **Deploy** always fails | That is intended until the product writes its deployment step |
