# FastAPI guide

Tests are in the [QA module](QA.md). See also [API](../../standards/api.md) and [Database](../../standards/database.md).

**Build**
- One modular application. Each module separates routes, schemas, service and models.
- Fixed versions in `requirements.txt` and `requirements-dev.txt`, or `uv.lock`. Ruff checks and formats.
- Settings are read and checked once at the start. A missing production setting stops the start.
- Start with [the workflow](ci.yml).

**Security**
- Schemas refuse unknown fields and limit lengths. Secrets are `SecretStr`.
- Every address requires sign-in unless it is listed as public. CORS names exact origins.
- The API documentation page is closed in production, unless the API is public.

**Deployment**
- Several stateless processes behind HTTPS, not as root. Long work goes to a background job.
- Migrations run once per deployment as their own step, not at the start of every process.
- `/health` for "running" and `/ready` for "database can be reached".
