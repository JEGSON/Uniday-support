# 02 — Project plan and risk register

## Milestones and resources

The milestones describe the available evidence and the planned release work. The
assessment deadline is 7 December 2026. The project uses a local workstation,
Python 3.12, Docker Compose, MongoDB Community, Mailpit and nginx. Git records
changes, pytest and Playwright check behaviour, and draw.io files hold the design
diagrams. All demonstration records are fictional.

| Milestone | Evidence available | Next acceptance activity |
| --- | --- | --- |
| Requirements | Role needs, data classification and BR/SR links | Check the [requirements](01-requirements.md) against the scenario and the archive decision. |
| Threat analysis and design | STRIDE, trust boundaries, access rules and diagrams | Walk through one boundary and one denied action in the demo. |
| Implementation | Account registration, three role views, case workflows, encrypted text and audit | Demonstrate student, staff and admin tasks using separate fictional accounts. |
| Testing | Unit, MongoDB, Mailpit and browser results | Check the [test report](06-test-plan.md) against the revision being submitted. |
| Local deployment | Fresh ZIP startup, healthy HTTPS stack and fictional student journey | Keep the reproducible procedure with the release. |
| Evaluation and release | Risk evaluation, AI-use record and export procedure | Review the disclosure, make the GitHub revision match the ZIP, and submit both through Moodle. |

## Preliminary risks

Likelihood and impact are qualitative estimates for this local demo. The indexed
threats and mitigations are in the [threat model](03-threat-model.md).

| Risk | Linked requirement and threat | Likelihood | Impact | Treatment and follow-up |
| --- | --- | --- | --- | --- |
| R-01 A copied session cookie is reused after logout | SR-01, T-10 | Medium | High | Signed sessions have idle and absolute limits. Individual revocation is **planned**. |
| R-02 An audit outage or privileged change removes evidence | SR-08, T-08, T-14 | Medium | High | Separate append and read access. Durable delivery, monitoring and protected retention are **planned**. |
| R-03 A case key is lost or exposed | SR-06, T-13 | Low | High | Keep the key out of Git and separate from case storage. Restore and rotation drills are **planned**. |
| R-04 Someone claims the wrong registry identity | SR-02, T-02, T-11 | Medium | High | Match unclaimed registry data and confirm a single-use link. Institutional identity is **planned**. |
| R-05 A user enters sensitive information or expects urgent help | SR-06, T-15 | Medium | High | Use fictional data and show that the demo is unmonitored. A real support and privacy process is **planned**. |
| R-06 Staff issue overlapping edits or reassignment conflicts | SR-05, T-05 | Medium | Medium | Conditional claims and version checks protect single writes. Cross-document transactions are **planned**. |
| R-07 Someone triggers lockouts or bypasses per-process rate limits | SR-09, T-16 | Medium | Medium | Short lockouts and per-IP limits reduce repeated attempts. Shared limits and monitoring are **planned**. |
| R-08 Metadata or old backups reveal information | SR-06, T-06, T-15 | Medium | High | Limit views and encrypt new case text. Backup recovery, retention and independent key storage are **planned**. |
