# Cloud Job Tracker API

I built this as a small, production-style backend for tracking job applications. The goal is simple: keep a private list of companies, positions, statuses, links, and notes while showing the kind of backend work that usually matters in a real service: authentication, ownership checks, persistence, migrations, tests, Docker, and a clear path to cloud deployment.

The API is the main part. A small React frontend lives in `web/`, and the whole stack deploys to Kubernetes with Helm and Terraform (see [Kubernetes deployment](#kubernetes-deployment-kind--helm--terraform)).

## What this project does

A user can:

- register with an email and password;
- log in and receive a bearer token;
- create job application records;
- list and filter only their own records;
- open, update, and delete their own records;
- see a small summary of applications by status.

The API stores data in PostgreSQL in normal local/Docker runs. The test suite uses an isolated SQLite database override so tests stay fast and do not depend on a local database container.

## Tech stack

- Python 3.12
- FastAPI
- Pydantic v2
- SQLAlchemy 2.x
- Alembic
- PostgreSQL
- JWT bearer authentication
- passlib + bcrypt for password hashing
- pytest + FastAPI TestClient/httpx
- Ruff
- Docker and Docker Compose

## API endpoints

Public endpoints:

```text
GET  /health
POST /auth/register
POST /auth/login
```

Authenticated endpoints:

```text
GET /users/me
POST /applications
GET /applications
GET /applications/{application_id}
PATCH /applications/{application_id}
DELETE /applications/{application_id}
GET /stats/summary
```

Application statuses:

```text
saved
applied
screening
technical_interview
offer
rejected
archived
```

## Project structure

```text
app/
  main.py                  # FastAPI app and router registration
  api/
    deps.py                # database session and current-user dependencies
    routes/
      health.py            # GET /health
      auth.py              # register/login
      users.py             # GET /users/me
      applications.py      # application CRUD endpoints
      stats.py             # summary endpoint
  core/
    config.py              # environment-based settings
    security.py            # password hashing and JWT helpers
  db/
    base.py                # SQLAlchemy declarative base
    session.py             # engine/session setup
  models/
    user.py                # users table
    application.py         # applications table and status enum
  schemas/
    auth.py                # auth request/response models
    user.py                # user response model
    application.py         # application request/response models
    stats.py               # stats response model
  services/
    auth_service.py        # user lookup, creation, credential checks
    application_service.py # CRUD with ownership checks
    stats_service.py       # per-user aggregation

alembic/
  env.py
  versions/                # database migrations

tests/                     # behavior and contract tests
Dockerfile
docker-compose.yml
pyproject.toml
```

The route layer stays thin. Most database work lives in services, while request and response shapes live in schemas. That makes the code easier to explain, test, and change.

## Run it locally

From the repository root:

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -e '.[dev]'
```

Start PostgreSQL with Docker Compose:

```bash
docker compose up -d db
```

Run migrations against the local PostgreSQL database:

```bash
alembic upgrade head
```

Start the API directly from the virtual environment:

```bash
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

Check that it is alive:

```bash
curl http://127.0.0.1:8000/health
```

Expected response:

```json
{"status":"ok"}
```

Swagger UI is available at:

```text
http://127.0.0.1:8000/docs
```

## Run with Docker Compose

Build and run the API container together with PostgreSQL:

```bash
docker compose up -d --build api
```

Check containers:

```bash
docker compose ps
```

Check the API through the published container port:

```bash
curl http://127.0.0.1:8080/health
```

The compose setup uses `db` as the PostgreSQL host inside the Docker network:

```text
postgresql+psycopg://postgres:postgres@db:5432/job_tracker
```

That is different from running the API directly on the host, where the database host is normally `localhost`.

To stop the API container:

```bash
docker compose stop api
```

To stop everything:

```bash
docker compose down
```

## Quick manual smoke test

Start the API first, either directly on port `8000` or through Docker Compose on port `8080`. The examples below use port `8080`.

Register a user:

```bash
curl -sS -X POST http://127.0.0.1:8080/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"email":"demo@example.com","password":"change-me-123","full_name":"Demo User"}'
```

Log in and copy the `access_token` from the response:

```bash
curl -sS -X POST http://127.0.0.1:8080/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"demo@example.com","password":"change-me-123"}'
```

Create an application. Replace `<TOKEN_FROM_LOGIN>` with the token returned by the login call:

```bash
curl -sS -X POST http://127.0.0.1:8080/applications \
  -H 'Content-Type: application/json' \
  -H 'Authorization: Bearer <TOKEN_FROM_LOGIN>' \
  -d '{
    "company":"Acme Corp",
    "position":"Backend Developer",
    "status":"applied",
    "source_url":"https://example.com/jobs/backend",
    "notes":"Sent CV and cover letter"
  }'
```

List applications:

```bash
curl -sS http://127.0.0.1:8080/applications \
  -H 'Authorization: Bearer <TOKEN_FROM_LOGIN>'
```

Check the summary:

```bash
curl -sS http://127.0.0.1:8080/stats/summary \
  -H 'Authorization: Bearer <TOKEN_FROM_LOGIN>'
```

## Tests and quality checks

Run the full test suite:

```bash
pytest -q
```

Run the linter:

```bash
ruff check .
```

Check the current Alembic migration head:

```bash
alembic heads
```

The usual local gate is:

```bash
pytest -q && ruff check . && alembic heads
```

There is also a small Docker contract test that checks the expected Dockerfile and Compose API service shape.

## Configuration

Runtime settings are read from environment variables, with local defaults for development:

```text
ENVIRONMENT=local
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/job_tracker
JWT_SECRET=change-me-local-only
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
CORS_ORIGINS=http://127.0.0.1:5173,http://localhost:5173
```

Outside `ENVIRONMENT=local` the API refuses to start unless `JWT_SECRET` is a random value of at least 32 characters, and configuration errors never print secret values. For a real deployment, `JWT_SECRET` and `DATABASE_URL` should be supplied by the platform or secret manager, not committed to the repository.

## Kubernetes deployment (kind + Helm + Terraform)

Everything runs locally on a [kind](https://kind.sigs.k8s.io/) cluster (Kubernetes nodes as Docker containers), at no cost.

```text
ops/ansible/toolchain.yml        Ansible playbook: installs kind, helm and terraform (pinned, sha256-checked)
deploy/helm/cloud-job-tracker/   Helm chart: API Deployment, Service, Ingress, Secret,
                                 PostgreSQL StatefulSet + volume, Alembic migration Job (hook)
infra/cluster/                   Terraform root 1: the kind cluster
infra/app/                       Terraform root 2: Traefik ingress, generated secrets, the app chart
scripts/e2e_kind.sh              build → terraform apply → smoke test → destroy (also run in CI)
```

```bash
ansible-playbook -i ops/ansible/inventory.ini ops/ansible/toolchain.yml
docker build -t cloud-job-tracker-api:dev .
terraform -chdir=infra/cluster init && terraform -chdir=infra/cluster apply
terraform -chdir=infra/app init && terraform -chdir=infra/app apply
curl http://cjt.localtest.me:8088/health/db        # *.localtest.me resolves to 127.0.0.1
terraform -chdir=infra/app destroy && terraform -chdir=infra/cluster destroy
```

Design notes:

- **Two Terraform roots.** Terraform can't configure the Kubernetes/Helm providers from a cluster it creates in the same run, so the cluster and the workloads are separate roots; `infra/app` reads the cluster's outputs from its state.
- **Secrets** are generated by Terraform (`random_password`) into a Kubernetes Secret; the chart only references it. `DATABASE_URL` is assembled in the pod from the secret password, so no password appears in a manifest. State files are git-ignored.
- **Migrations** run once per install/upgrade as a Helm hook Job, never in every replica.
- **Probes:** liveness on `/health` (the process answers), readiness on `/health/db` (it can reach the database) — a pod without a database gets no traffic but is not restarted.
- **Hardening:** the image runs as UID 10001; pods use `runAsNonRoot`, a read-only root filesystem, no Linux capabilities and the default seccomp profile.
- **Ingress:** Traefik. The Kubernetes ingress-nginx project was retired in March 2026, so a new setup should not start on it.
- **CI** (GitHub Actions): tests and lint, `terraform fmt`/`validate`, `helm lint`, then the same end-to-end script on a fresh kind cluster.

## Engineering choices

- The API is user-scoped: application records are always queried together with the current user's id.
- Missing or non-owned application records return `404`, so the API does not reveal whether another user's record exists.
- Password hashes are never returned in API responses.
- PATCH uses partial updates instead of overwriting unspecified fields.
- Stats always return every known status, even when the count is zero.
- Tests use a database override to keep API tests isolated and repeatable.
- Docker Compose uses a PostgreSQL service name (`db`) inside the container network instead of `localhost`.

## What I would improve next

Before calling the project finished, I would still add:

- a managed cluster (GKE) or Cloud Run target for the same chart, with a remote Terraform state;
- structured logging and metrics;
- pagination for long application lists;
- a couple of extra filters, such as company name or date range;
- OpenAPI examples for the main request bodies.

