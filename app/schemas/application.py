from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.application import ApplicationStatus


class ApplicationCreate(BaseModel):
    company: str = Field(min_length=1, max_length=255)
    position: str = Field(min_length=1, max_length=255)
    job_url: str | None = Field(default=None, max_length=2048)
    status: ApplicationStatus = ApplicationStatus.saved
    applied_at: datetime | None = None
    notes: str | None = None


class ApplicationUpdate(BaseModel):
    company: str | None = Field(default=None, min_length=1, max_length=255)
    position: str | None = Field(default=None, min_length=1, max_length=255)
    job_url: str | None = Field(default=None, max_length=2048)
    status: ApplicationStatus | None = None
    applied_at: datetime | None = None
    notes: str | None = None


class ApplicationRead(BaseModel):
    id: str
    company: str
    position: str
    job_url: str | None
    status: ApplicationStatus
    applied_at: datetime | None
    notes: str | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
