# Testing standards

This is the master copy for all Colorslover products, based on "Product Testing Standards" 1.0. It says what must be
tested. How a product does it is in its own `docs/testing/test-plan.md`, made from
[the template](../quality/TEST-PLAN.md).

## 1. What to verify

| Quality | Cover |
|---|---|
| Correct function | Critical journeys, business rules, correct, wrong and boundary input, API and database, regression, safe errors |
| Security | Sign-in, permissions, data of other people, input, secrets, packages, misuse, privacy, logs |
| Availability | Health check, failing dependencies, timeouts and retries, deployment, rollback, alerts |
| Data integrity | Restart, constraints and transactions, backup with a demonstrated restore, export, deletion, offline changes, migrations |
| Reliability | Expected load, peaks, long use, lifecycle, bad networks, simultaneous changes, no duplicated records or charges |
| Compatibility | The declared list of devices, systems, browsers and screen sizes. Never imply that everything is supported |
| Usability and accessibility | Labels, feedback, error recovery, contrast, text size, touch targets, keyboard, screen reader |

Never claim an availability, speed or load figure that was not measured.

## 2. Levels

| Level | For | Runs |
|---|---|---|
| Static | Formatting, linting, types, secrets, packages | Every pull request |
| Unit | Rules and calculations | Every pull request |
| Integration and API | Real database, permissions, contracts | Every pull request |
| End to end | A few critical journeys on a production build | Every pull request, or before a release when slow |
| Performance, recovery | Measured targets | Before a release that affects them |
| Manual | Real devices, usability, screen reader | Before a release |

- Every new function has tests for success, wrong input and missing permission.
- A corrected fault gets a test that fails without the correction.
- Tests are never weakened or removed to get a pass.
- Coverage shows what was forgotten; it is not a target by itself. It must not fall without a reason.

## 3. Web and accessibility method

- Browser tests use the Playwright test package of the product and run in its workflow.
- Widths 320, 390, 768 and 1200 pixels, and text at 200%.
- Keyboard alone, with a visible focus. Contrast at least 4.5 to 1 for text and 3 to 1 for controls.
- An automatic accessibility check finds only a part of the problems, so the critical journeys are also done by keyboard
  and with a screen reader before a public launch.
- Performance: write down the target first (for example, answer time with 10,000 records), then measure on a
  production build with invented data.

## 4. Severity and release gates

| Severity | Meaning | Before a release |
|---|---|---|
| Critical | Data breach, major data loss, core service unavailable, or widespread severe failure | Blocks |
| High | Major function unusable, serious security weakness, or significant effect on users | Blocks |
| Medium | Material problem with a workaround or limited effect | Repair, or the owner accepts the risk in writing |
| Low | Cosmetic or minor | Track with an owner and a date |

A release needs all of these:
- Critical journeys and security checks pass on the final build.
- No open critical or high defect.
- Recovery was demonstrated where data is stored.
- The supported platforms were checked; monitoring and rollback are ready.
- Known limits and accepted risks are recorded, with a Go or No-Go from the owner.

## 5. Extra cases by product

| Product | Also test |
|---|---|
| Games | Loop, scoring, collisions, levels, saved progress, rewards, ads, purchases, pause and resume, offline, device performance |
| Planners | Create, edit, delete, dragging, calendar, search, reminders, synchronisation, export, account deletion |
| AI and APIs | Separation of customers, failing model, timeouts, limits, retrieval quality, sensitive data, cost. See [AI evaluation](../quality/AI-EVALUATION.md) |

## 6. Data and evidence

- Use invented people. Tests never touch the data somebody works with, and refuse to run on a database that is not a
  test database.
- Record build, environment, command or case, and the result: Pass, Fail, Blocked or Not applicable.
- "Passed" is only for what ran on the final state. Say what was not tested.
- No passwords, tokens or personal data in evidence.
