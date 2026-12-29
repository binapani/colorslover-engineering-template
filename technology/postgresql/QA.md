# PostgreSQL QA module

Consider:
- Tests on real PostgreSQL in the same main version as production, never on a substitute.
- All migrations on an empty database, and the newest one on a copy with data.
- Models and migrations agree (`alembic check` or the equivalent).
- Every constraint refuses wrong data.
- Two simultaneous changes: no lost update, no duplicate and no deadlock.
- Important queries with a realistic number of invented records.
- Backup and restore, with a comparison of the records.
