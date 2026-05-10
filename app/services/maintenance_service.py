"""Maintenance task tracking for motel equipment and facilities."""
from datetime import date
from sqlalchemy.orm import Session
from app.models.maintenance import MaintenanceTask


def create_task(
    session: Session,
    equipment_name: str,
    issue_description: str,
    priority: str = "normal",
    equipment_location: str = "",
    staff_id: int = None,
    scheduled_date: date = None,
) -> MaintenanceTask:
    task = MaintenanceTask(
        equipment_name=equipment_name,
        equipment_location=equipment_location,
        issue_description=issue_description,
        priority=priority,
        staff_id=staff_id,
        scheduled_date=scheduled_date,
        status="open",
    )
    session.add(task)
    session.commit()
    session.refresh(task)
    return task


def update_task(session: Session, task_id: int, **kwargs) -> MaintenanceTask:
    task = session.get(MaintenanceTask, task_id)
    for key, value in kwargs.items():
        if hasattr(task, key):
            setattr(task, key, value)
    if kwargs.get("status") == "completed" and not task.completed_date:
        task.completed_date = date.today()
    session.commit()
    return task


def get_open_tasks(session: Session) -> list[MaintenanceTask]:
    return (
        session.query(MaintenanceTask)
        .filter(MaintenanceTask.status.in_(["open", "in_progress"]))
        .order_by(MaintenanceTask.priority.desc())
        .all()
    )


def get_all_tasks(session: Session) -> list[MaintenanceTask]:
    return session.query(MaintenanceTask).order_by(MaintenanceTask.created_at.desc()).all()
