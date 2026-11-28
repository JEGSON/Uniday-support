# 01 — Requirements

## Business objectives

The university support team needs a consistent way to handle requests currently
managed through email and spreadsheets. Unidays Support gives students one place
to submit and track requests, gives staff an assigned queue and a case history, and
gives administrators counts and security activity for oversight. The aim is to
reduce misdirected disclosures, missed handovers and changes that are hard to
investigate.

The Flask and MongoDB application is a local COM7033 demonstration. The sample
registry uses fictional names and identifiers with course labels adapted from an
attributed public dataset. The demo uses Mailpit and is unmonitored. Its urgent flag
is a label for staff, with no emergency response or guaranteed response time.
See [dataset source and licence](dataset-licence.md) and the
[assessment scenario](#references).

## Business requirements by role

### Students

| ID | Need | Acceptance behaviour |
| --- | --- | --- |
| BR-01 | Sign in to the correct workspace. | An active student reaches the student dashboard. Staff and administrators reach their own dashboards under the same sign-in policy. Invalid or inactive accounts get a generic failure. |
| BR-02 | Register using a university record. | Match an unclaimed student ID and email. Create an inactive account and send an expiring verification link. The recipient chooses the final password during confirmation. Mailpit demonstrates this locally. |
| BR-03 | Apply for support and monitor progress. | Choose academic, financial, wellbeing, disability, accommodation or other support. Submit a description, view the saved request and its status, and reply when staff are awaiting a response. An unrelated student's request returns 404. |

### Support staff

| ID | Need | Acceptance behaviour |
| --- | --- | --- |
| BR-04 | Find work and handle assigned requests. | See limited metadata in the unassigned queue. Claim an available request before reading its content. View or act on a case only while assigned to it. |
| BR-05 | Maintain an accurate case record. | Update status, send a message, add private notes, reassign to eligible staff or archive an assigned case. Reject stale edits. Archive removes the case from student and staff views while retaining its data. |

### Administrators

| ID | Need | Acceptance behaviour |
| --- | --- | --- |
| BR-07 | Control access to privileged accounts. | An authorised operator provisions staff and admin accounts by CLI after separately checking identity for activation. Registration always creates a student. The web UI cannot grant privileged roles or change an admin account. |
| BR-08 | Oversee workload, accounts and security activity. | See aggregate case counts and a limited account list. Activate or deactivate eligible student and staff accounts, and demote eligible staff. Review a filtered audit timeline. Case descriptions, conversations and staff notes are outside the admin workflow. |

### All roles

| ID | Need | Acceptance behaviour |
| --- | --- | --- |
| BR-06 | Keep support records confidential. | Students see their own shared conversation and assigned staff see it with private notes. App views limit access by role. Case text is encrypted before it reaches MongoDB. |
| BR-09 | Keep core workflows usable during routine misuse or failure. | Bound input and limit repeated sign-in attempts. If a required data service is unavailable, return a clear error so users know the operation could not be completed. |

The scenario's New and Closed stages correspond to the interface labels **Received**
and **Done**. The workflow also supports Assigned, In progress and Awaiting Student.
Admin workload aggregates exclude archived records. Archived records remain in
storage under the existing access restrictions.

## Security requirements and links to evidence

The focus column uses confidentiality, integrity and availability. Each requirement
keeps its existing project ID and evidence links. See the
[traceability matrix](05-traceability-matrix.md), [threat model](03-threat-model.md)
and [recorded test plan](06-test-plan.md) for the evidence and its scope.

| ID | Business link | Focus | Requirement and status | Trace |
| --- | --- | --- | --- | --- |
| SR-01 | BR-01 | Confidentiality, integrity | Verify passwords with Argon2id and return generic failures. Clear the session on sign-in, expire idle sessions and reject inactive accounts. **Implemented locally.** Individual revocation of copied cookies is **planned**. | T-01 → M-01 → TC-01 |
| SR-02 | BR-02 | Integrity, confidentiality | Require a validated registry match, an atomic claim and an expiring single-use token stored as a hash. Activate by CSRF-protected POST. **Implemented with Mailpit.** Institutional identity and mail are **planned**. | T-02 → M-02 → TC-02 |
| SR-03 | BR-03 | Confidentiality, integrity | Set the owner from the signed-in student. Check the owner for reads and replies, accept replies only while awaiting a response, and return 404 for missing or inaccessible cases. **Implemented locally.** | T-03 → M-03 → TC-03 |
| SR-04 | BR-04 | Confidentiality, integrity | Restrict the queue to permitted metadata, acquire the claim in one conditional write and check staff role and assignment on case detail and changes. **Implemented locally.** | T-04 → M-04 → TC-04 |
| SR-05 | BR-05 | Integrity, availability | Use CSRF-protected POSTs, allowed status transitions and an assignment and version check on updates. Retain archived records with their access restrictions. **Implemented locally.** Retention and disposal rules are **planned**. | T-05 → M-05 → TC-05 |
| SR-06 | BR-06 | Confidentiality, integrity | Encrypt case text with Fernet and bind it to its case reference and field. Exclude private notes from student queries and case text from admin responses. **Implemented locally.** Tested key rotation and recovery are **planned**. | T-06 → M-06 → TC-06 |
| SR-07 | BR-07 | Integrity, confidentiality | Validate scalar input before queries, derive roles on the server and reserve privileged account creation for the CLI. Limit web account changes to eligible targets. **Implemented locally.** | T-07 → M-07 → TC-07 |
| SR-08 | BR-08 | Integrity, confidentiality, availability | Append audit events without passwords, raw tokens or case text. Give the audit viewer a separate read-only database identity. **Implemented with best-effort delivery.** Durable delivery and log retention controls are **planned**. | T-08 → M-08 → TC-08 |
| SR-09 | BR-09 | Availability | Limit sign-in attempts per IP and temporarily lock accounts after repeated failures. Bound request sizes and return safe errors on expected service failures. **Implemented in one local process.** Shared rate limits and recovery testing are **planned**. | T-09 → M-09 → TC-09 |

OWASP ASVS guides the choice of verifiable requirements. OWASP Top 10 and STRIDE
help identify risks to analyse in Stage 3. The password length and blocklist
decisions draw on NIST SP 800-63B-4. These are project requirements and trace
identifiers. See [references](#references).

## Data classification

Access below describes the application's normal paths. “App” means server-side
writes through the named workflow. Database and host operators hold separate
operational privileges. Case metadata remains readable in storage to support
queues and statistics.

| Scenario attribute or project field | Sensitivity and impact | Who can read | Who can write and how it is protected |
| --- | --- | --- | --- |
| Student ID `student_id` | Confidential identity data | Student submits their own value. Account and registry services use it for matching or sign-in. | Registry importer loads the trusted record. Enrollment copies the matched ID. The server validates the ID and MongoDB enforces uniqueness. |
| Student name `full_name` | Confidential identity data | Account and registry services use it during enrollment. Administrators see the name in the limited account list. | Enrollment takes it from the registry. The privileged-account CLI sets staff and admin names. Staff case queues use a generic student label. |
| Course `course` | Confidential student information | Registry and account services use it during enrollment. | The registry importer loads the course and enrollment copies it. The submitted value cannot override the trusted course. |
| Support request ID `reference` | Confidential case identifier | Owner and assigned staff. Staff can see references for unassigned cases in their queue. | The app generates a random reference. Queries enforce ownership or assignment independently of the reference. |
| Support category `category` | Confidential metadata that can suggest a support need | Owner and staff in the allowed queue or case view receive a display label. Admins see grouped totals with small category groups suppressed. | Student selects a category from an allowlist at creation. The app stores the accepted category. |
| Support request description and replies `student_updates` | Restricted content. It may reveal health, disability or financial details. | Student owner and assigned staff. | Student provides an initial description and can reply when invited. Assigned staff can send shared messages. The app limits length and encrypts the text with Fernet. |
| Submission date `created_at` | Confidential case metadata | Staff see case age in the permitted queue. | The app sets a UTC timestamp at creation. |
| Case status `status` | Confidential workflow data. Wrong status can delay support. | Student owner and staff in permitted views. Admins see aggregate counts. | The app sets the initial status and applies allowed staff transitions or the student reply transition. Updates use conditional writes. |
| Internal staff notes `staff_notes` | Restricted staff-only content. Notes may contain health or other sensitive information. | Assigned staff only through the case view. | Assigned staff append notes through a protected update. The app encrypts note text and excludes notes from student queries. |
| Last updated date `updated_at` | Confidential case metadata | Student owner and staff in permitted views. | The app records a UTC timestamp when a case changes. |
| Assigned support staff `assigned_to` | Confidential staff and case-link data | Case service reads the ID to check assignment. Staff see whether a case appears in their assigned queue. | The app sets the ID through a claim or validated reassignment to eligible staff. |
| Owner `owner_id` | Confidential link between a case and a student | Case service uses it as an access predicate. | The app sets it from the signed-in student at creation. |
| Urgent flag `urgent` | Confidential priority metadata | Staff see the urgency label in permitted queue or case views. | Student selects the flag at creation. The app validates the value and shows a warning about the unmonitored demo. |
| Role and account state `role`, `is_active`, verification flags | Restricted access-control data | Account service reads these fields. Users reach their workspace and admins see a limited role and status projection. | Enrollment assigns student. The CLI provisions privileged roles. Eligible activation, deactivation and demotion are separate admin actions with server checks. |
| Version `version` | Restricted integrity control | Case service and assigned staff update form. | The app increments it on changes. A staff form supplies the expected version, and the update must match it. |
| Archive flag `archived` | Restricted record-lifecycle control | Case service uses it to exclude archived records from student and staff views. | An assigned officer initiates archive. The app checks assignment, CSRF and version before setting the flag. |
| Email and registry claim fields | Confidential identity and enrollment data | Auth and registry services. Mailpit receives local verification messages in the demo. | The importer sets identity data. The app records claim and verification changes using separate database identities. |
| Password hash, verification token and encryption key | Restricted credential or secret | Auth service reads hashes. Link recipient receives the raw token. Deployment operators and the encryption service use the encryption key. | The app hashes passwords with Argon2id and stores token digests for verification. Operators generate keys outside Git. Token expiry and single use are enforced by the app. |
| Audit type, time, actor ID, source IP, optional target and case references or change values | Restricted investigation data. IDs and IP addresses can identify people. | Admin viewer shows event, time, actor ID and IP. Its application projection excludes the optional change details. | App services append bounded events. Separate MongoDB identities handle writes and reads. Case text and credentials are excluded from new events. |

## Ethical legal and professional requirements

- **Lawful use.** For real deployment, the university must identify who acts as
  controller and document the purpose and Article 6 lawful basis. Where content
  reveals health or another special category, document a separate Article 9
  condition and the applicable Data Protection Act 2018 safeguards. A data
  protection impact assessment and institutional review are **planned** before
  any real processing. See ICO (2026) and the [Data Protection Act 2018](https://www.legislation.gov.uk/ukpga/2018/12/schedule/1).
- **Data minimisation and confidentiality.** Use fictional records for coursework.
  Collect data needed to record and manage a request, restrict access by role and
  assignment, and keep case text out of audit events. A retention and disposal
  schedule for cases, audit IPs and backups is **planned** (ICO, n.d.-a).
- **Transparency and ethical handling.** Tell users what is collected, who can see it
  and how to get help. The demo explains that requests are unmonitored. A
  service-specific privacy notice covering purpose, recipients, retention and
  rights is **planned** for real deployment (ICO, n.d.-b).
- **Professional accountability.** Protect credential files and keys, review
  permission changes and keep test results and known gaps with their evidence.
  The local audit log supports investigation when available. A production owner,
  escalation process and audit recovery procedure are **planned**.

## References

Information Commissioner's Office. (n.d.-a). *Principle (c): Data minimisation*.
https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/data-protection-principles/a-guide-to-the-data-protection-principles/data-minimisation/

Information Commissioner's Office. (n.d.-b). *Right to be informed*.
https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/individual-rights/individual-rights/right-to-be-informed/

Information Commissioner's Office. (2026). *Special category data*.
https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/lawful-basis/a-guide-to-lawful-basis/special-category-data

Leeds Trinity University. (2026). *COM7033 Assessment 1 scenario 2026–27*
[Module assessment scenario].

Microsoft. (2022, August 25). *Microsoft Threat Modeling Tool threats*.
https://learn.microsoft.com/en-us/azure/security/develop/threat-modeling-tool-threats

OWASP Foundation. (2025a). *OWASP Application Security Verification Standard 5.0.0*.
https://asvs.owasp.org/

OWASP Foundation. (2025b). *OWASP Top 10:2025*.
https://top10.owasp.org/2025/

Temoshok, D., Fenton, J. L., Choong, Y.-Y., Lefkovitz, N., Regenscheid, A., Galluzzo, R.,
& Richer, J. (2025). *Digital identity guidelines: Authentication and authenticator
management* (NIST SP 800-63B-4). National Institute of Standards and Technology.
https://doi.org/10.6028/NIST.SP.800-63B-4

*Data Protection Act 2018*, c. 12, sch. 1 (UK).
https://www.legislation.gov.uk/ukpga/2018/12/schedule/1
