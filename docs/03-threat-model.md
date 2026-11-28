# 03 — Threat model

Students, support staff and administrators use a browser. The Flask process holds
separate MongoDB connection identities and the case encryption key. Deployment
operators provision staff and admin accounts from a CLI. The local HTTPS demo
terminates TLS at nginx and uses standalone MongoDB and Mailpit.

## Data flows and trust boundaries

[Editable draw.io data flow diagram](diagrams/01-data-flow.drawio)

```mermaid
flowchart LR
  B[Browser] -->|HTTPS and session| N[nginx]
  N -->|Internal HTTP| F[Flask app]
  O[Operator CLI] -->|Create staff or admin| F
  F -->|Hashes and account state| A[(auth_db)]
  F -->|Trusted identity and claim state| R[(registry_db)]
  F -->|Encrypted text and case metadata| C[(cases_db)]
  F -->|Append events and read separately| U[(audit_db)]
  F -->|SMTP verification link| P[Mailpit]
  P -->|Local inbox| B
```

| Boundary | Data crossing it | Control and reason |
| --- | --- | --- |
| B1 Browser → nginx → Flask | Credentials, cookies, case input and responses | HTTPS protects browser traffic in the TLS demo. Flask checks CSRF, validates fields and authorises by role and record. Internal proxy traffic uses HTTP. |
| B2 Flask → auth_db | Password hashes, account flags and token hashes | Auth database credentials are scoped to that logical database. Argon2id and token hashing limit exposure if stored records are disclosed. |
| B3 Flask → registry_db | Identity fields and claim state | Registry service uses a separate connection. The app can read and update claims. The importer has its own credentials. MongoDB permissions apply to the collection, beyond individual claim fields. |
| B4 Flask → cases_db | Encrypted case text, linked IDs and workflow metadata | Ownership and assignment constrain reads and writes. Fernet protects text before storage. The separate statistics identity can read the case collection and the app returns aggregates. |
| B5 Flask → audit_db | Event type, actor, time, IP and selected identifiers | One identity appends events and a separate identity reads them. The deployment writer can also create indexes. Reader output is projected and paginated. |
| B6 Flask → Mailpit → browser | Local email verification link | Tokens are random, expire and are consumed by a CSRF-protected confirmation. Mailpit is suitable for a local demonstration with fictional identities. |
| B7 Operator CLI → app services | Privileged account details and activation decision | Operators supply passwords without terminal echo. Privileged creation is unavailable in web registration and CLI activation relies on an independent identity check. |

## STRIDE threats and controls

| Threat | STRIDE | Asset and impact | Linked requirement | Mitigation | Status and evidence |
| --- | --- | --- | --- | --- | --- |
| T-01 Credential guessing | Spoofing | Accounts and case confidentiality | SR-01 | M-01 Argon2id, generic failure and temporary lockout | Implemented. TC-01 |
| T-02 Registry impersonation | Spoofing | Student identity and account ownership | SR-02 | M-02 Atomic registry claim and mailbox-link confirmation | Implemented locally. Institutional identity is planned. TC-02 |
| T-03 IDOR through a changed case reference | Information disclosure | Another student's case | SR-03 | M-03 Owner predicate and identical 404 for missing or inaccessible records | Implemented. TC-03 |
| T-04 Access beyond assignment | Elevation of privilege, information disclosure | Staff cases and private notes | SR-04 | M-04 Staff role and assignment checks, queue projection | Implemented. TC-04 |
| T-05 Forged or stale update | Tampering | Case state and handover history | SR-05 | M-05 CSRF, allowed transitions and conditional version writes | Implemented. TC-05 |
| T-06 Database reader or moved ciphertext | Information disclosure, tampering | Case text and note integrity | SR-06 | M-06 Fernet and case and field binding | Implemented for text. Metadata remains visible. TC-06 |
| T-07 NoSQL operators or forged role fields | Tampering, elevation of privilege | Queries, roles and records | SR-07 | M-07 Scalar validation, allowlists and server-owned role | Implemented. TC-07 |
| T-08 Denied changes or lost audit events | Repudiation | Investigation evidence | SR-08 | M-08 Append content-free events and expose a bounded viewer | Implemented with best-effort delivery. Durable delivery is planned. TC-08 |
| T-09 Repeated requests exhaust resources | Denial of service | Sign-in and service availability | SR-09 | M-09 Request bounds, local IP limits and safe service errors | Implemented per process. Shared limits are planned. TC-09 |
| T-10 Session fixation or replay after logout | Spoofing | Signed session and account identity | SR-01 | M-10 Clear session on sign-in, apply cookie flags and expire idle sessions | Implemented for fixation and expiry. Revocation of a copied cookie is planned. TC-01 |
| T-11 Verification token replay | Spoofing, tampering | Account activation | SR-02 | M-11 Check expiry and the current token digest in the atomic activation update | Implemented. TC-02 |
| T-12 Account enumeration | Information disclosure | Existence of accounts and registry records | SR-01, SR-02 | M-12 Generic outcomes and dummy password verification | Implemented for response handling. Timing equalisation is planned. TC-01, TC-02 |
| T-13 Key exposure or loss | Information disclosure, denial of service | Encrypted case text | SR-06 | M-13 Keep the key outside Git and use key IDs | Implemented for local keys. Rotation, backup and restore drills are planned. TC-06 |
| T-14 Audit tampering | Tampering, repudiation | Recorded event integrity | SR-08 | M-14 Split reader and append permissions and restrict web audit access | Implemented for those identities. Protection against privileged host tampering is planned. TC-08 |
| T-15 Insider reads or last-admin lockout | Information disclosure, elevation of privilege, denial of service | Cases and administration | SR-06, SR-07 | M-15 Restrict case access and reject web changes to admin accounts | Implemented for app roles. Host/operator monitoring is planned. TC-04, TC-07 |
| T-16 Deliberately trigger temporary lockouts | Denial of service | Legitimate student sign-in | SR-09 | M-16 Combine per-IP limits with time-bounded account lockout | Implemented locally. Distributed abuse and recovery testing is planned. TC-09 |

STRIDE definitions follow Microsoft (2022). The OWASP Top 10 provides the web-risk
categories used alongside STRIDE. The full references are in
[01-requirements](01-requirements.md).
