# Technology modules

`GUIDE.md` covers build, security and deployment. `QA.md` lists what to test. `ci.yml` is the workflow; `new_product.py` copies
it to `.github/workflows/ci-<technology>.yml`, because GitHub runs workflows only from there. Copy only the modules the
product uses.

| Module | Workflow |
|---|---|
| `angular/` | `ci.yml` |
| `fastapi/` | `ci.yml`, with PostgreSQL |
| `dotnet/` | `ci.yml` |
| `postgresql/` | Part of the FastAPI workflow |
| `unity/` | None; needs a Unity license |
| `ai-rag/` | None; evaluation belongs to the product |

`codeql.yml` is a deeper code analysis for public repositories or with a Code Security license.

SQL Server has no module yet. Add one when a product uses it. Confirm the stack and its supported versions first.
