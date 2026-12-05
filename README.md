# Unidays Support

I built Unidays Support for COM7033 Assessment 1 as a secure case-management prototype. It shows how a university could replace support requests held in email and spreadsheets with a controlled workflow for students and support staff. The records in this project are fictional. This is a local demonstration, not a live or emergency support service.

## What the system does

- **Students** register against a fictional eligibility list, verify through local development email, submit a request and follow its progress. They can permanently delete their own request only while it is new and no staff member has claimed it.
- **Support staff** see a limited queue, claim requests and work only on cases assigned to them. They can send student-visible updates, keep private notes, change status, reassign and archive cases.
- **Administrators** manage eligible accounts and view audit activity and aggregate workload information. The overview does not return case narratives or private notes.
- **Operators** import the fictional registry and provision staff or administrator accounts from the command line.

## Design and security

The app uses Python, Flask and MongoDB. Account, registry, case and audit data use separate logical databases on one MongoDB server. Statistics use a separate read identity on the case database, and audit reads and writes use separate identities. The app encrypts case narratives, student updates and staff notes before storing them. It hashes passwords with Argon2id and stores verification tokens as hashes.

The project keeps editable diagrams and exported images in `docs/diagrams/`. The updated role and data-flow diagrams show the student withdrawal boundary and the content-free audit event.

The app also checks roles, case ownership and staff assignment on the server. It validates inputs, uses CSRF protection, limits repeated requests, and checks a case version before staff updates so a stale page cannot silently overwrite newer work. The case delete operation uses one conditional database delete: it succeeds only for the student's own untouched, unassigned request. A content-free audit event may remain after the case text is deleted.

These controls make the local assessment prototype safer to demonstrate. They do not make it ready for real student data. Institutional identity checks, production secret management, key rotation and recovery, shared rate limits, durable audit handling, retention rules, monitoring, accessibility review and a privacy impact assessment remain future work.

## Run the isolated local demonstration

I use Docker Compose for the demonstration because it starts the app, MongoDB, nginx and local Mailpit with separate credentials and a dedicated data volume. Use Docker Compose v2, Python 3.12, OpenSSL and a terminal. Run commands from the project root.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m scripts.prepare_deployment
mkdir -p deploy/certs
openssl req -x509 -newkey rsa:3072 -sha256 -nodes -days 365 \
  -keyout deploy/certs/localhost.key -out deploy/certs/localhost.crt \
  -subj /CN=localhost -addext 'subjectAltName=DNS:localhost,IP:127.0.0.1'
docker compose -p unidays-stage7 --profile dev -f compose.deploy.yaml up -d --build
```

`prepare_deployment` creates local credentials and encryption keys in ignored environment files. It refuses to overwrite existing files. Keep those files and the certificate key out of Git; back up the case-encryption key separately because losing it makes encrypted case text unreadable.

Before importing the example registry, review the fictional CSV and run the importer in dry-run mode:

```bash
docker compose -p unidays-stage7 --profile dev --profile tools \
  -f compose.deploy.yaml run --rm registry-importer
```

If the preview is as expected, apply it:

```bash
docker compose -p unidays-stage7 --profile dev --profile tools \
  -f compose.deploy.yaml run --rm registry-importer --apply
```

Open the app at <https://localhost:5443>. The browser will warn that the local certificate is self-signed. Mailpit is at <http://127.0.0.1:18025>; it captures verification messages locally and does not prove ownership of a real university account.

### Create administrator and staff accounts

Run the command for the role you need from the project root while the demo stack is running. Use fictional details for the demonstration.

**Administrator account**

```bash
docker compose -p unidays-stage7 --profile dev -f compose.deploy.yaml \
  run --rm app python -m scripts.create_admin --role admin --activate
```

**Staff account**

```bash
docker compose -p unidays-stage7 --profile dev -f compose.deploy.yaml \
  run --rm app python -m scripts.create_admin --role staff --activate
```

Both commands prompt for a full name, staff ID, email address, password and password confirmation. The password must meet the application's requirements, including 15 to 128 characters, and is hidden as you type.

`--activate` makes the account available for sign-in immediately. The operator must independently verify the person before using it. Omit `--activate` to create an inactive account.

### Stop the demonstration

Check the running services and stop them with:

```bash
docker compose -p unidays-stage7 --profile dev -f compose.deploy.yaml ps
docker compose -p unidays-stage7 --profile dev -f compose.deploy.yaml stop
```

The named MongoDB volume remains after `stop`. Use `down -v` only when you intend to delete this demonstration's database and have checked whether you need a backup. MongoDB's initial user setup runs only when that volume is first created.

## Tests

Install the development tools with `python -m pip install -r requirements-dev.txt`. A plain `python -m pytest -q` runs the tests that do not need external services; MongoDB, Mailpit, browser and `mongosh` tests are opt-in and will be skipped unless their test environment is configured.

To run the complete suite without those environment-based skips, provide an isolated disposable MongoDB test URI, start local Mailpit, install the Playwright Chromium browser (or set its executable path), and make Docker available for the `mongosh` check. Then run:

```bash
TEST_MONGODB_URI='<isolated test database URI>' \
TEST_MAILPIT=1 RUN_BROWSER_TESTS=1 RUN_MONGOSH_TESTS=1 \
PLAYWRIGHT_CHROMIUM_EXECUTABLE='<local Chromium or Chrome path>' \
python -m pytest -q -rs --cov=app --cov=db --cov=services --cov-report=term --cov-fail-under=70
```

Do not point `TEST_MONGODB_URI` at a development, shared or production database. The integration fixtures create and remove uniquely named `unidays_test_` databases.

The Mailpit test defaults to local ports 1025 for SMTP and 8025 for the inbox API.
If the disposable stack publishes other ports, set `TEST_MAILPIT_SMTP_PORT` and
`TEST_MAILPIT_API_PORT`. The `mongosh` check uses the `mongodb` service in the
active Docker Compose project. Point it at the same disposable instance as the
test URI.

## Project files

- `app.py`, `services/` and `db.py` contain the application and its data/security logic.
- `templates/` and `static/` contain the student, staff and administrator screens, styles and browser scripts.
- `tests/` contains unit, integration and opt-in browser tests.
- `scripts/` contains registry, deployment and account setup helpers.
- `compose.deploy.yaml`, `Dockerfile` and `deploy/` describe the isolated deployment.
- `COM7033_Unidays_Support_Assessment_Master.docx` contains the assessment record, requirements, threat model, design rationale, test evidence, evaluation, deployment guide and a proposed production-readiness plan. The plan describes work to do; it is not evidence that the production controls are in place.
- `docs/diagrams/` contains six diagram sets with PNG previews. The data-flow, use-case and deployment-topology diagrams have editable draw.io sources; the updated data-flow and use-case diagrams also have SVG exports.
