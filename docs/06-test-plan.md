# 06 — Test plan and recorded results

## Environment and scope

The release verification run on 28 November 2026 used Python 3.12.13, the Flask test
client, temporary local MongoDB databases, local Mailpit and headless Chrome via
Playwright. With the browser, Mailpit and mongosh checks enabled, it reported **113
passed** and **86.40% statement coverage** for `app`, `db` and `services`, against a
**70% target**. The local MongoDB administrator created and removed the disposable
test databases. All test data is fictional. See [the deployment guide](08-deployment.md)
for separate checks of deployment permissions. Coverage excludes scripts and other
browser combinations and does not measure security effectiveness, branch coverage
or manual accessibility.

From a fresh ZIP extraction, the default run completed with **78 passed** and **35
skipped** because external checks were disabled. A separate
[fresh deployment check](08-deployment.md#fresh-zip-deployment-check) completed
registration, verification, sign-in and case creation through nginx.

## Traceable tests

| TC | Description | Requirement | STRIDE | Expected | Actual | Result |
| --- | --- | --- | --- | --- | --- | --- |
| TC-01 | Argon2id hash and verify, sign-in and deactivated sessions | SR-01 | Spoofing | Good credentials work, invalid credentials fail, inactive accounts lose access | Hash round trip and dummy-check paths covered. The existing session was refused after account deactivation. | Pass |
| TC-02 | Registry matching and token verification | SR-02 | Spoofing, tampering | Only one claim succeeds, token expires and works once | Concurrent claim, expiry, replay and local Mailpit journey passed. | Pass |
| TC-03 | Create a case and try a different owner's reference | SR-03 | Information disclosure | Owner sees saved request. Second student receives 404 | Flask and browser owner-isolation checks returned the expected outcomes. | Pass |
| TC-04 | Role, assignment and staff-note access | SR-04 | Elevation of privilege, information disclosure | Only assigned staff see details and notes. Students see only the shared thread | Queue projection, claim, role refusal and browser note isolation passed. | Pass |
| TC-05 | CSRF, stale forms, reassignment and archive | SR-05 | Tampering | Missing token fails, stale update cannot overwrite, archive hides and retains the record | Protected actions rejected missing CSRF. Stale edits conflicted. Archived cases disappeared from user views and active workload counts. | Pass |
| TC-06 | Encrypt case text and inspect stored data | SR-06 | Information disclosure, tampering | Encrypted fields hide test markers. Wrong key and moved or altered ciphertext fail | The mongosh check found ciphertext without the fictional markers. The encryption tests rejected wrong context and keys. | Pass |
| TC-07 | Forged owner, status or role, NoSQL operators and XSS | SR-07 | Tampering, elevation of privilege, information disclosure | Untrusted fields cannot alter ownership, state or privilege. Output escapes text | Validation rejected operator-shaped values such as `{"$ne": ""}`. Forged values had no effect and the XSS marker was escaped. | Pass |
| TC-08 | Audit evidence and admin controls | SR-08 | Repudiation | Successful actions are recorded without case text. Web actions cannot change an administrator | Student, staff and admin events were recorded in integration tests. Admin-change attempts were denied. | Pass |
| TC-09 | Brute force, request limits and missing services | SR-09 | Denial of service | Repeated attempts trigger a temporary lockout or IP limit. Errors stay generic | Local thresholds and failure responses passed in the tested process. | Pass |

Three browser tests exercise student creation, cross-student denial, and staff note
privacy. The mongosh check uses a fictional record in a throwaway database. A
deactivated existing session is refused in `test_deactivation_blocks_existing_session_on_next_request`.
Bandit and pip-audit findings and repeat instructions are in
[case-security-verification](case-security-verification.md); the Stage 5 controls and
their focused tests are in [hardening-review](hardening-review.md).

## Browser and accessibility checks

| Check | Actual result | Status |
| --- | --- | --- |
| Mobile layout at 360 CSS pixels | Landing, sign-in, sign-up and nine student, staff and admin screens stayed within the viewport on the final Chrome run. Staff queue rows previously overflowed, so the reference and date can now wrap. | Passed on sampled screens |
| Keyboard focus | The first Tab showed a visible 3px outline on the skip link in each role view. Enter opened the staff archive dialog. Escape closed it and restored focus to the trigger. | Passed on sampled controls |
| Solid-colour contrast | Body text 11.32:1, secondary text 6.98:1, primary button text 10.42:1, error text 7.03:1 and focus outline on the page background 6.57:1. Results use the project colour tokens. | Sampled |
| Assistive technology and more display states | Screen-reader runs, translucent surfaces, zoom and combinations of browsers and devices. | Planned |
| Recovery and real deployment | Production TLS, backup restore, key rotation and a newly provisioned institutional identity flow. | Planned |

How to repeat the complete suite and set the required environment flags is described in
[case-security-verification](case-security-verification.md). Do not paste credentials,
keys or real case contents into reports.
