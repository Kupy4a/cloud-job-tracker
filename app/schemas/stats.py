from pydantic import BaseModel


class StatsSummary(BaseModel):
    total: int
    saved: int = 0
    applied: int = 0
    screening: int = 0
    technical_interview: int = 0
    offer: int = 0
    rejected: int = 0
    archived: int = 0
