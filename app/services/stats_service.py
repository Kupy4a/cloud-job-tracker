from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.application import Application, ApplicationStatus
from app.models.user import User
from app.schemas.stats import StatsSummary


def get_summary(db: Session, user: User) -> StatsSummary:
    rows = db.execute(
        select(Application.status, func.count())
        .where(Application.user_id == user.id)
        .group_by(Application.status)
    ).all()

    counts = {status.value: 0 for status in ApplicationStatus}
    for status, count in rows:
        counts[status] = count

    return StatsSummary(total=sum(counts.values()), **counts)
