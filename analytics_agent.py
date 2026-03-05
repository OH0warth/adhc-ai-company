from __future__ import annotations
from sqlalchemy.orm import Session
from ..models import Opportunity, AuditLog
from ..llm import complete

SYSTEM = "You are a startup market analyst. Return concise, structured outputs."

def generate_opportunities(db: Session, n: int = 5) -> list[Opportunity]:
    prompt = f"""Generate {n} micro-business opportunities for an autonomous digital holding company.
For each: title, problem, audience, monetization, and a 0-100 score.
Return JSON array."""
    res = complete(prompt, system=SYSTEM)

    # Try to parse JSON; fallback to simple seeded examples.
    opportunities: list[Opportunity] = []
    import json
    try:
        data = json.loads(res.text.strip().splitlines()[-1])  # often last line if user pastes
        if not isinstance(data, list):
            raise ValueError("Not a list")
    except Exception:
        data = [
            {"title": "Local service lead router", "problem": "Small businesses miss calls/leads", "audience": "local trades", "monetization": "pay-per-lead", "score": 78},
            {"title": "Etsy listing optimizer", "problem": "Sellers struggle with SEO and copy", "audience": "Etsy sellers", "monetization": "subscription", "score": 74},
            {"title": "Meeting follow-up autopilot", "problem": "Teams forget action items", "audience": "SMBs", "monetization": "subscription", "score": 72},
        ][:n]

    for item in data[:n]:
        opp = Opportunity(
            title=item.get("title","Untitled")[:200],
            problem=item.get("problem",""),
            audience=item.get("audience",""),
            monetization=item.get("monetization",""),
            score=float(item.get("score", 0.0)),
            status="new",
            metadata={"source": "research_agent", "llm": res.raw.get("mode", "unknown")}
        )
        db.add(opp)
        opportunities.append(opp)

    db.add(AuditLog(actor="research_agent", action="generate_opportunities", details={"n": n, "llm_mode": res.raw.get("mode")}))
    db.commit()
    for o in opportunities:
        db.refresh(o)
    return opportunities
