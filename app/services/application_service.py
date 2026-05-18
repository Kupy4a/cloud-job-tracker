from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.application import Application, ApplicationStatus
from app.models.user import User
from app.schemas.application import ApplicationCreate, ApplicationUpdate


def create_application(db: Session, user: User, data: ApplicationCreate) -> Application:
    application = Application(
        user_id=user.id,
        company=data.company,
        position=data.position,
        job_url=data.job_url,
        status=data.status.value,
        applied_at=data.applied_at,
        notes=data.notes,
    )
    db.add(application)
    db.commit()
    db.refresh(application)
    return application


def list_applications(
    db: Session,
    user: User,
    status: ApplicationStatus | None = None,
) -> list[Application]:
    statement = select(Application).where(Application.user_id == user.id)
    if status is not None:
        statement = statement.where(Application.status == status.value)
    statement = statement.order_by(Application.created_at.desc())
    return list(db.scalars(statement).all())


def get_application(db: Session, user: User, application_id: str) -> Application | None:
    return db.scalar(
        select(Application).where(
            Application.id == application_id,
            Application.user_id == user.id,
        )
    )


def update_application(
    db: Session,
    user: User,
    application_id: str,
    data: ApplicationUpdate,
) -> Application | None:
    application = get_application(db, user, application_id)
    if application is None:
        return None

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if isinstance(value, ApplicationStatus):
            value = value.value
        setattr(application, field, value)

    db.commit()
    db.refresh(application)
    return application


def delete_application(db: Session, user: User, application_id: str) -> bool:
    application = get_application(db, user, application_id)
    if application is None:
        return False

    db.delete(application)
    db.commit()
    return True
