from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_dockerfile_runs_api_on_cloud_run_compatible_port():
    dockerfile = ROOT / "Dockerfile"

    assert dockerfile.exists()
    content = dockerfile.read_text()
    assert "FROM python:3.12-slim" in content
    assert "EXPOSE 8080" in content
    assert "uvicorn" in content
    assert "app.main:app" in content
    assert "0.0.0.0" in content
    assert "8080" in content


def test_docker_compose_has_api_service_wired_to_postgres():
    compose = (ROOT / "docker-compose.yml").read_text()

    assert "api:" in compose
    assert "build: ." in compose
    assert "DATABASE_URL: postgresql+psycopg://postgres:postgres@db:5432/job_tracker" in compose
    assert "JWT_SECRET: local-dev-secret-change-me" in compose
    assert '"8080:8080"' in compose
    assert "condition: service_healthy" in compose


def test_dockerfile_uses_port_from_cloud_run_environment():
    content = (ROOT / "Dockerfile").read_text()

    assert "${PORT:-8080}" in content


def test_dockerfile_runs_as_numeric_non_root_user():
    content = (ROOT / "Dockerfile").read_text()

    assert "USER 10001" in content
