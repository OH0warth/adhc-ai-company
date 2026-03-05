from __future__ import annotations
from sqlalchemy.orm import Session
from sqlalchemy import select, func
from ..models import Project, Metric, AuditLog

def portfolio_summary(db: Session) -> dict:
    projects = db.execute(select(Project)).scalars().all()
    total = len(projects)
    stages = {}
    for p in projects:
        stages[p.stage] = stages.get(p.stage, 0) + 1

    # Example: compute last known MRR per project if metric exists
    mrr = db.execute(select(func.sum(Metric.value)).where(Metric.name == "mrr")).scalar() or 0.0

    summary = {"projects_total": total, "stages": stages, "portfolio_mrr": float(mrr)}
    db.add(AuditLog(actor="analytics_agent", action="portfolio_summary", details=summary))
    db.commit()
    return summary
