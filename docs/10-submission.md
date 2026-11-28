# Submission checklist

COM7033 Assessment 1 is due on 7 December 2026. The brief asks for the GitHub
repository URL and a ZIP of the complete artefact through Moodle. The repository
should contain the project, its supporting documents, its development history and
the AI-use statement.

| Assessment evidence | Where to find it |
| --- | --- |
| Scenario, role needs and data classification | [Requirements](01-requirements.md) |
| SSDLC milestones and preliminary risk analysis | [Project plan](02-project-plan-risk.md) |
| STRIDE, trust boundaries, storage decisions and access rules | [Threat model](03-threat-model.md) and [design diagrams](04-design.md) |
| Scenario to test links | [Traceability matrix](05-traceability-matrix.md) |
| Secure implementation | [Implementation review](implementation-review.md), `app.py`, `services/`, `tests/` and Git history |
| Expected and actual test outcomes | [Test plan](06-test-plan.md) and [security checks](case-security-verification.md) |
| Limits, trade-offs, ethics and alternatives | [Evaluation](07-evaluation.md) |
| Reproducible local setup | [Deployment guide](08-deployment.md) |
| AI use and evidence | [AI use statement](09-ai-use.md) and [Word appendix](COM7033-Review-Notes.docx) |

## Release checks

1. Review the disclosure against your full work history and retain dated evidence
   of any additional assistance. Review the evaluation and use observations you
   can support in your own demonstration.
2. Check the archive criterion. The scenario explicitly names archive. The
   marking criteria also name delete. The implemented workflow retains the case
   and removes it from active views. Permanent deletion and a retention policy
   remain planned.
3. Review the final changes, commit them to the feature branch and use a pull
   request for the release revision. The GitHub URL given to the marker should
   show the same source and documentation as the Moodle ZIP.
4. Export the reviewed revision and inspect the file list. Keep local secrets, raw
   data, backups, certificate keys and virtual environments outside the archive.
5. Open the ZIP, Word appendix and draw.io files before uploading. Upload the ZIP
   and the matching GitHub URL to the assessment submission point in Moodle.

From the repository root, after committing the release revision:

```bash
git status --short --branch
git log --oneline -12
mkdir -p submission
git archive --format=zip --prefix=Unidays-Support/ \
  --output=submission/COM7033-Unidays-Support.zip HEAD
unzip -t submission/COM7033-Unidays-Support.zip
```

Suggested commit message `feat: finalise COM7033 evidence and demo safeguards`.

Source: Leeds Trinity University. (2026). *COM7033 Assessment 1 brief 2026–27*
[Module assessment brief].
