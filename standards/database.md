# Database standards

For every relational database. PostgreSQL details are in the `postgresql` technology module.

## Tables
- What must always be true is a constraint in the database, not only a check in the code.
- Moments are stored in UTC with a time zone type, calendar days as dates, and money as an exact decimal type.
- What happens to related records on deletion is decided on purpose.
- An index names the query that needs it.

## Migrations
- Every change is a reviewed migration in Git. An applied migration is never edited; write a new one.
- **Forward only.** If going back would lose data, the way back is the backup, and the migration says so.
- The previous version of the application must keep working: first add, then change the code, later remove.
- Removing a column, table or records needs its own approval.

**With real data**, in this order:
1. Backup, and a restore of it into a new database.
2. Migration of that restored copy, and a comparison of all old records.
3. Approval, with the result.
4. Migration of the real database, and the same comparison.

## Use
- One request is one transaction. No network calls while it is open.
- "Look first, then insert" is not safe with several users. Use a unique constraint.
- Lock records in a fixed order.
- The application has its own database user with only the rights it needs.
- Never empty, drop or reset a database without explicit approval, also not a test database.
