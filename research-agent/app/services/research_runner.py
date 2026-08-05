from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.agents.graph import build_research_graph
from app.database.tables import ResearchRun, ResearchSource
from app.services.openai_research import OpenAIResearchService
from app.services.vector_store import store_research


def run_research(db: Session, run_id: str) -> None:
    run = db.get(ResearchRun, run_id)
    if not run:
        return
    try:
        run.status = "running"
        db.commit()
        graph = build_research_graph(OpenAIResearchService())
        result = graph.invoke({"topic": run.topic})
        run.report_markdown = result["report"]
        run.status = "completed"
        run.completed_at = datetime.now(timezone.utc)
        for source in result.get("sources", []):
            db.add(ResearchSource(research_run_id=run.id, **source))
        db.commit()
        store_research(run.id, run.topic, run.report_markdown)
    except Exception as exc:
        db.rollback()
        run = db.get(ResearchRun, run_id)
        if run:
            run.status = "failed"
            run.error_message = str(exc)[:2000]
            db.commit()

