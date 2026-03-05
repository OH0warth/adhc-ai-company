from __future__ import annotations
from sqlalchemy.orm import Session
from sqlalchemy import select
from .models import Task
from .agents.builder_agent import execute_build_task
from .agents.marketing_agent import execute_marketing_task

def run_task(task_id: int, db: Session) -> dict:
    task = db.execute(select(Task).where(Task.id == task_id)).scalar_one()
    task.status = "running"
    db.commit()

    try:
        if task.type == "build":
            return execute_build_task(db, task)
        elif task.type == "marketing":
            return execute_marketing_task(db, task)
        else:
            task.status = "done"
            task.result = {"note": "No executor implemented for this task type."}
            db.commit()
            return task.result
    except Exception as e:
        task.status = "failed"
        task.result = {"error": str(e)}
        db.commit()
        return task.result
