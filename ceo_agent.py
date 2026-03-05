from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select, desc
from .db import Base, engine, get_db
from .models import Opportunity, Project, Task
from .schemas import OpportunityCreate, OpportunityOut, ProjectCreate, ProjectOut, TaskCreate, TaskOut, CycleRequest
from .agents.research_agent import generate_opportunities
from .agents.ceo_agent import run_cycle
from .agents.analytics_agent import portfolio_summary
from .queue import get_queue

app = FastAPI(title="ADHC Orchestrator API", version="0.1.0")

@app.on_event("startup")
def _startup():
    Base.metadata.create_all(bind=engine)

@app.get("/health")
def health():
    return {"ok": True}

# Opportunities
@app.post("/opportunities", response_model=OpportunityOut)
def create_opportunity(payload: OpportunityCreate, db: Session = Depends(get_db)):
    opp = Opportunity(**payload.model_dump(), status="new")
    db.add(opp)
    db.commit()
    db.refresh(opp)
    return opp

@app.get("/opportunities", response_model=list[OpportunityOut])
def list_opportunities(db: Session = Depends(get_db), limit: int = 50):
    opps = db.execute(select(Opportunity).order_by(desc(Opportunity.created_at)).limit(limit)).scalars().all()
    return opps

@app.post("/opportunities/generate", response_model=list[OpportunityOut])
def auto_generate_opportunities(n: int = 5, db: Session = Depends(get_db)):
    opps = generate_opportunities(db, n=n)
    return opps

# Projects
@app.post("/projects", response_model=ProjectOut)
def create_project(payload: ProjectCreate, db: Session = Depends(get_db)):
    # Ensure opp exists
    opp = db.execute(select(Opportunity).where(Opportunity.id == payload.opportunity_id)).scalar_one_or_none()
    if not opp:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    proj = Project(**payload.model_dump(), stage="incubating")
    db.add(proj)
    opp.status = "adopted"
    db.commit()
    db.refresh(proj)
    return proj

@app.get("/projects", response_model=list[ProjectOut])
def list_projects(db: Session = Depends(get_db), limit: int = 50):
    projs = db.execute(select(Project).order_by(desc(Project.created_at)).limit(limit)).scalars().all()
    return projs

# Tasks
@app.post("/tasks", response_model=TaskOut)
def create_task(payload: TaskCreate, db: Session = Depends(get_db)):
    task = Task(**payload.model_dump(), status="queued")
    db.add(task)
    db.commit()
    db.refresh(task)
    return task

@app.get("/tasks", response_model=list[TaskOut])
def list_tasks(db: Session = Depends(get_db), limit: int = 100):
    tasks = db.execute(select(Task).order_by(desc(Task.created_at)).limit(limit)).scalars().all()
    return tasks

@app.post("/tasks/{task_id}/enqueue")
def enqueue_task(task_id: int, db: Session = Depends(get_db)):
    task = db.execute(select(Task).where(Task.id == task_id)).scalar_one_or_none()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    q = get_queue()
    job = q.enqueue("worker.worker.execute_task", task_id)
    return {"enqueued": True, "job_id": job.id}

# Cycles
@app.post("/cycle/run")
def cycle_run(req: CycleRequest, db: Session = Depends(get_db)):
    result = run_cycle(db, mode=req.mode, max_new_opportunities=req.max_new_opportunities)
    # Enqueue newly created tasks
    q = get_queue()
    created = db.execute(select(Task).where(Task.status == "queued").order_by(desc(Task.created_at)).limit(50)).scalars().all()
    enq = 0
    for t in created:
        # avoid enqueueing tasks multiple times by marking payload
        if t.payload.get("enqueued"):
            continue
        q.enqueue("worker.worker.execute_task", t.id)
        t.payload["enqueued"] = True
        enq += 1
    db.commit()
    return {"cycle": result, "tasks_enqueued": enq}

@app.get("/portfolio/summary")
def portfolio(db: Session = Depends(get_db)):
    return portfolio_summary(db)
