from __future__ import annotations
from sqlalchemy.orm import Session
from ..models import Task, AuditLog
from ..llm import complete

SYSTEM = "You are a growth marketer. Provide concrete first-week actions."

def execute_marketing_task(db: Session, task: Task) -> dict:
    prompt = f"""Create a marketing plan for:
{task.title}

Context:
{task.description}

Return JSON with keys: channels, first_week_actions, copy_variants (3 headlines)."""
    res = complete(prompt, system=SYSTEM)

    import json
    try:
        plan = json.loads(res.text.strip().splitlines()[-1])
        if not isinstance(plan, dict):
            raise ValueError("Not dict")
    except Exception:
        plan = {
            "channels": ["SEO", "Cold email", "Communities"],
            "first_week_actions": ["Publish 3 landing pages variants", "Email 50 prospects", "Post in 3 communities"],
            "copy_variants": ["Stop losing leads.", "Turn chaos into follow-ups.", "The autopilot for your workflow."]
        }

    task.result = {"plan": plan, "llm_mode": res.raw.get("mode")}
    task.status = "done"
    db.add(AuditLog(actor="marketing_agent", action="execute_marketing_task", details={"task_id": task.id}))
    db.commit()
    return task.result
