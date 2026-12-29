# .NET and ASP.NET Core guide

Tests are in the [QA module](QA.md). See also [API](../../standards/api.md) and [Database](../../standards/database.md).

**Build**
- A supported .NET version, fixed in `global.json`. Nullable types on; warnings are errors in the workflow.
- Package versions in one place (`Directory.Packages.props`) when there are several projects.
- Start with [the workflow](ci.yml).

**Security**
- Authorization is required by default; public addresses are marked explicitly.
- Local secrets are in user secrets, production secrets in a secret store, never in `appsettings.json`.
- Errors use Problem Details without stack traces in production.

**Deployment**
- Publish a Release build. Health checks for running and ready.
- Entity Framework migrations are applied as a reviewed script or bundle, not at the start of the application.
