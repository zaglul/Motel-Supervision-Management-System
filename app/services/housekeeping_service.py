"""Housekeeping task management."""
from datetime import date
from sqlalchemy.orm import Session
from app.models.housekeeping import HousekeepingTask
from app.models.room import Room


def create_task(
    session: Session,
    room_id: int,
    task_type: str,
    scheduled_date: date,
    staff_id: int = None,
    priority: str = "normal",
    notes: str = "",
) -> HousekeepingTask:
    task = HousekeepingTask(
        room_id=room_id,
        staff_id=staff_id,
        task_type=task_type,
        scheduled_date=scheduled_date,
        priority=priority,
        notes=notes,
        status="pending",
    )
    session.add(task)
    session.commit()
    session.refresh(task)
    return task


def update_task_status(session: Session, task_id: int, new_status: str, notes: str = "") -> HousekeepingTask:
    from datetime import datetime, timezone
    task = session.get(HousekeepingTask, task_id)
    task.status = new_status
    if new_status == "in_progress":
        task.started_at = datetime.now(timezone.utc)
    elif new_status == "completed":
        task.completed_at = datetime.now(timezone.utc)
        # Mark room as available once cleaned
        room = session.get(Room, task.room_id)
        if room.status == "cleaning":
            room.status = "available"
    if notes:
        task.notes = notes
    session.commit()
    return task


def get_todays_tasks(session: Session) -> list[HousekeepingTask]:
    return (
        session.query(HousekeepingTask)
        .filter(HousekeepingTask.scheduled_date == date.today())
        .order_by(HousekeepingTask.priority.desc())
        .all()
    )


def get_all_tasks(session: Session) -> list[HousekeepingTask]:
    return session.query(HousekeepingTask).order_by(HousekeepingTask.scheduled_date.desc()).all()


def assign_task(session: Session, task_id: int, staff_id: int) -> HousekeepingTask:
    task = session.get(HousekeepingTask, task_id)
    task.staff_id = staff_id
    session.commit()
    return task
