# PostgreSQL guide

The general rules are in the [Database standards](../../standards/database.md).

**Build**
- `TIMESTAMPTZ` for moments, `DATE` for days, `NUMERIC` for money, `UUID` for public keys.
- Fixed choices are text with a `CHECK`, which is easier to change than an enum type.
- Index foreign keys that are searched. Read `EXPLAIN (ANALYZE, BUFFERS)` with realistic amounts before adding others.
- On a large table in use, create indexes with `CONCURRENTLY` and add constraints as `NOT VALID` first, then validate.
- Set `lock_timeout` for migrations, so that they give up instead of blocking everybody.

**Security**
- Separate users for the application and for migrations. The application is never a superuser.
- Encrypted connections, no public network address. Row-level security as a second protection when several customers
  share tables.

**Operation**
- Limit the number of connections with a pool. Set `statement_timeout` for the application.
- Hosted: automatic backups with point-in-time recovery. Local: `pg_dump -Fc`, tested with `pg_restore` into a new
  database.
- Watch connections, slow queries (`pg_stat_statements`), locks, storage and autovacuum.
