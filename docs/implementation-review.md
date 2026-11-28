# Implementation review

The Flask entry point wires routes and services together. `db.py` holds the
separate MongoDB connections. The `services/` package contains account,
authorisation, case, encryption and audit logic. `templates/` and `static/`
hold the interface. `tests/` contains the automated checks and `scripts/`
contains operator setup tools. The checked-in `.env.example` has placeholders.
Ignore rules cover real environment files, deployment keys, raw data, caches,
virtual environments and release ZIPs.

| Technique | Why it is used | Code and evidence |
| --- | --- | --- |
| Argon2id password hashing | Raises the cost of offline guessing after an auth data disclosure. | `services/passwords.py`, TC-01 |
| Server-side input validation | Rejects operator-shaped values and forged field types before database operations. | `services/users.py`, `services/cases.py`, TC-07 |
| Flask-WTF CSRF | Blocks cross-site form submissions that use a signed-in browser. | `app.py`, TC-05 |
| Flask-Login and cookie controls | Clear prior session state and limit how long a signed-in cookie can be used. | `app.py`, TC-01 |
| Flask-Limiter and temporary lockout | Slow repeated sign-in attempts while bounding lockout time. | `app.py`, `services/auth.py`, TC-09 |
| Fernet encryption | Protects descriptions, replies and notes against a database reader without the key. | `services/case_crypto.py`, TC-06 |
| Role, owner and assignment checks | Keep private records out of unrelated dashboards and direct URLs. | `services/decorators.py`, `services/cases.py`, TC-03 and TC-04 |
| Separate audit writer and reader | Preserve a trail of actions and limit the web viewer's database access. | `services/audit.py`, `services/audit_viewer.py`, TC-08 |
| Conditional case writes | Reject stale versions, invalid transitions and competing claims. | `services/cases.py`, TC-04 and TC-05 |

Case creation derives the owner on the server. Viewing requires the appropriate
role and relationship. The same 404 covers a missing case and an inaccessible
case on an otherwise permitted case route. Staff actions require assignment and
a matching version. Archiving retains the record, hides it from staff and student
views, and excludes it from admin workload counts. Audit delivery is best
effort. These behaviours are linked in the [test plan](06-test-plan.md).

The comments in `services/cases.py` explain the conditional writes, and
`services/enrollment.py` documents the registry compensation and token guard.
The remaining comment priorities are to explain the shared configuration loop
in `db.py` and the difference between the HTTP health check and database readiness
in `compose.deploy.yaml`. The [deployment guide](08-deployment.md) records that
distinction. The mobile, contrast and keyboard checks are recorded in the
[test plan](06-test-plan.md).

## Git evidence

The checked-out history includes these existing commits. The assessment changes
in the working tree should be reviewed and committed through the feature branch.

| Commit | Recorded subject |
| --- | --- |
| `4385cb4` | feat: encrypt case data and add secure local deployment |
| `54a4fbc` | feat: secure student and staff case workflows |
| `307097a` | feat: prepare fictional student registry from UCI courses |
| `79c1586` | feat: connect admin dashboard to local records |
| `8d01919` | feat: connect staff queue to assigned student cases |
| `5d57fe9` | feat: save student requests with owner-scoped access |
| `29c1acd` | feat: add admin oversight dashboard previews |
| `3e0ad69` | feat: add secure accounts and role-based dashboards |

Use a short subject that names the change and add a body when it helps explain an
access rule or a test. For example, `fix: keep archived cases out of admin workload`
describes the behaviour clearly.
