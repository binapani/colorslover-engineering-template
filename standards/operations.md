# Operations standards

## Release
1. Raise `VERSION` and write the section in `CHANGELOG.md`, through a pull request.
2. Complete the [release record](../docs/templates/RELEASE.md).
3. Start the workflow **Release**. It checks the version and that all checks passed, and creates a **draft**.
4. The owner reads the draft and publishes it. Only this makes the release public and creates the tag.

## Deployment
- Start the workflow **Deploy** with a published version. It fails until the product has written its deployment step.
- The same build goes to the test environment first, then to production.
- Set the variable `SMOKE_TEST_URL` for each environment. The deployment counts only when this address answers.

## Rollback
- Decide before the release who may roll back and what triggers it.
- Services: start **Deploy** again with the previous version. This works only when the database still fits the previous
  version; see [Migrations](database.md#migrations).
- Games in a store: stop the staged rollout, then publish a corrected build with a higher build number. An installed
  version cannot be taken back.
- Data: restore from backup only with approval, because everything after the backup is lost.
- Practise the rollback once before the first public release.

## Monitoring
A hosted product has before launch:
- a health address that also checks the database,
- structured logs with a request ID, following the [log rules](security.md#logs),
- alerts for failure, error rate, slow answers and full storage that reach a person, tested once,
- a cost limit or budget alert.

Games and apps have crash reporting, when the privacy information covers it.

## Backup
- Write down the acceptable loss (RPO) and recovery time (RTO).
- Backups run automatically, are encrypted and are kept apart from the database.
- A backup counts only after a restore was tested. Repeat it every quarter and after large changes.

## Containers
Use one when the target needs it, not by default.
- Small base image with a fixed version, and a build in stages without build tools in the result.
- Runs without root rights, holds no secret, and has a health check and a `.dockerignore`.
- Scan the image before release and rebuild it regularly.

## Maintenance
- Weekly: Dependabot proposals and the result of the scheduled **Security** workflow.
- Every quarter: restore test, access rights, and support dates of languages and frameworks.
- A large version upgrade is its own task with a plan, not a side effect.
