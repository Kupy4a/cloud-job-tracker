from app.db.base import Base
from app.models.application import Application, ApplicationStatus
from app.models.user import User


def test_user_model_declares_expected_table_and_columns():
    columns = User.__table__.columns

    assert User.__tablename__ == "users"
    assert "id" in columns
    assert "email" in columns
    assert "full_name" in columns
    assert "password_hash" in columns
    assert "created_at" in columns
    assert columns["email"].unique is True
    assert columns["email"].index is True


def test_application_model_declares_expected_table_columns_and_statuses():
    columns = Application.__table__.columns

    assert Application.__tablename__ == "applications"
    assert "id" in columns
    assert "user_id" in columns
    assert "company" in columns
    assert "position" in columns
    assert "job_url" in columns
    assert "status" in columns
    assert "applied_at" in columns
    assert "notes" in columns
    assert "created_at" in columns
    assert "updated_at" in columns
    assert columns["user_id"].index is True
    assert [status.value for status in ApplicationStatus] == [
        "saved",
        "applied",
        "screening",
        "technical_interview",
        "offer",
        "rejected",
        "archived",
    ]


def test_model_metadata_contains_users_and_applications_tables():
    assert "users" in Base.metadata.tables
    assert "applications" in Base.metadata.tables
