# 04 — Design

## Diagrams

The editable draw.io files open in diagrams.net. Each diagram describes the local
demonstration.

| Diagram | What it shows |
| --- | --- |
| [Data flow and trust boundaries](diagrams/01-data-flow.drawio) | Browser, HTTPS proxy, Flask, each database, Mailpit and CLI. |
| [UML use cases by role](diagrams/02-use-cases.drawio) | Student, staff, administrator and operator actions. |
| [Registration and verification](diagrams/03-student-verification.drawio) | Registry claim, inactive account, local mail and atomic activation. |
| [Student case submission](diagrams/04-case-submission.drawio) | Owner derivation, encryption, insert and audit event. |
| [Staff case update](diagrams/05-staff-case-update.drawio) | Assignment and expected version check, update, or conflict. |

## Components and data boundaries

The following UML is a conceptual view of current modules, not a claim that every box
is a Python class. The MongoDB collections are separate logical stores; one Flask
process can still hold multiple identities and the encryption key.

```mermaid
classDiagram
  class FlaskRoutes {+signIn() +studentCase() +staffCase() +adminOverview()}
  class AuthService {+authenticate() +load_user()}
  class EnrollmentService {+register() +confirm()}
  class CaseService {+create_student_case() +get_student_case() +claim_case() +update_staff_case()}
  class CaseCrypto {+encrypt_text() +decrypt_text()}
  class AuditService {+record()}
  class MongoAccess {+get_users() +get_registry() +get_cases() +get_audit_collection()}
  FlaskRoutes --> AuthService
  FlaskRoutes --> EnrollmentService
  FlaskRoutes --> CaseService
  FlaskRoutes --> AuditService
  CaseService --> CaseCrypto
  CaseService --> MongoAccess
  EnrollmentService --> MongoAccess
  AuditService --> MongoAccess
```

## Registration sequence

```mermaid
sequenceDiagram
  actor Student
  participant Flask
  participant Registry
  participant AuthDB
  participant Mailpit
  Student->>Flask: POST validated signup + CSRF
  Flask->>Registry: Atomically claim matching ID and email
  Registry-->>Flask: matched / no match
  opt matched
    Flask->>AuthDB: Create inactive student and token hash
    Flask->>Mailpit: Send local verification link
  end
  Flask-->>Student: Neutral response
  Student->>Flask: GET confirmation page; POST token and new password
  Flask->>AuthDB: Check expiry and atomically activate
  Flask-->>Student: Generic outcome
```

Mailpit is a development mailbox and does not verify a real institutional address.
The initial signup password is not the final active credential: the mailbox-link holder
sets that password during confirmation. A crash between registry claim and account
creation can strand a claim because the local server is standalone.

## Student case and staff update sequence

```mermaid
sequenceDiagram
  actor Student
  actor Staff
  participant Flask
  participant Cases as Case service / MongoDB
  participant Audit as Audit writer
  Student->>Flask: POST new request + CSRF
  Flask->>Cases: Validate, derive owner, encrypt and insert
  Cases-->>Flask: Opaque reference
  Flask->>Audit: Append case_created (best effort)
  Staff->>Flask: POST claim + CSRF
  Flask->>Cases: Conditional unassigned claim
  Staff->>Flask: POST action, version and CSRF
  Flask->>Cases: Check assignment/version, encrypt note if needed
  Cases-->>Flask: Updated or conflict
  Flask->>Audit: Append change metadata (best effort)
```

## RBAC matrix

| Action | Student | Staff | Admin |
| --- | --- | --- | --- |
| View/create own case; reply when awaiting student | Yes, owner scoped | No student route | No case-content route |
| See unassigned queue metadata | No | Yes; claim required for detail | Aggregate metadata only |
| View/update assigned case and private notes | No | Yes, assigned cases only | No |
| Archive/reassign a case | No | Yes, assigned case, version and CSRF | No |
| View case counts | No | No | Yes, aggregated across unarchived cases |
| View user list and audit timeline | No | No | Yes, limited fields and separate audit reader |
| Deactivate/reactivate eligible users; demote eligible staff to student | No | No | Yes, subject to server checks; never modify an admin through this UI |
| Create privileged account or promote in web UI | No | No | No; operator uses CLI |

Admin reactivation requires the corresponding identity-verification flags; user listing
is limited to 100 entries. The controls apply to the running application; database or
host operators are more privileged.

## Data storage

MongoDB fits the case record because status, version, assignment and bounded
updates can change in one document operation. A relational database such as
SQLite was a workable local alternative. The selected design favours MongoDB's
conditional document writes and separate collection permissions. It still needs
explicit field validation, limits and indexes.

- **Separate stores.** `auth_db` holds accounts and token digests, `registry_db`
  holds trusted identity and claim state, `cases_db` holds cases, and `audit_db`
  holds events. Separate users reduce the permissions attached to each connection.
  Flask holds several connections, so an app-process compromise crosses those
  logical boundaries.
- **Query and growth.** Unique identities and case references support lookups.
  Case queues and audit views use filters, and admin output aggregates inside
  MongoDB. Growing request threads, queue reads and aggregate scans still need
  capacity and index measurement. Pagination for case queues and a measured
  retention policy are **planned**.
- **Availability.** A replica set would support multi-document transactions and
  improve service recovery. The demo uses a standalone node and single worker.
  Shared rate limiting and infrastructure resilience are **planned**.

## Decisions and rejected alternatives

| Decision | Alternative considered | Reason and remaining cost |
| --- | --- | --- |
| Argon2id for passwords | Fast SHA-256 | Raises the cost of offline password guessing. Verification consumes memory, so attempt limits matter. SHA-256 is used for random verification tokens. |
| Owner and assignment predicates | Hide links in templates | Enforces access in queries even for direct requests. Queue access remains useful through a limited projection. |
| Fernet for case text | Plaintext, or database-side storage encryption alone | Protects selected text against a database reader without the key. Status and dates remain queryable. |
| Conditional version writes | Last write wins | A stale form cannot overwrite a recent change. Staff refresh and retry after a conflict. |
| Registry and Mailpit for the demo | Institutional SSO | Demonstrates the identity flow with local tools and fictional data. Real verification is planned. |
| Separate audit reader and writer | Shared read-write identity | The web viewer cannot edit events. Best-effort delivery can lose events during an outage. |
| Retained archive | Permanent deletion from the staff view | Keeps the record for accountability and removes it from user views and workload counts. A policy for later disposal is planned. |

See [07-evaluation](07-evaluation.md) for remaining risks and production alternatives.
