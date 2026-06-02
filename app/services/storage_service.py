"""
Storage Service: Manages SQLite/PostgreSQL persistence for research reports,
queries, workflow traces, and agent decisions using SQLAlchemy.
"""
import json
from datetime import datetime

from sqlalchemy import (
    Column,
    DateTime,
    Float,
    Integer,
    String,
    Text,
    create_engine,
)
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import settings
from app.utils.logging import setup_logger

logger = setup_logger("storage_service")

engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {},
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


class ResearchSession(Base):
    """Stores a single research session record."""
    __tablename__ = "research_sessions"

    id = Column(Integer, primary_key=True, index=True)
    trace_id = Column(String(64), unique=True, index=True)
    query = Column(Text, nullable=False)
    status = Column(String(32), default="pending")
    score = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    report_markdown = Column(Text, nullable=True)
    report_json = Column(Text, nullable=True)


class AgentDecision(Base):
    """Logs individual agent decisions during a workflow."""
    __tablename__ = "agent_decisions"

    id = Column(Integer, primary_key=True)
    trace_id = Column(String(64), index=True)
    agent_name = Column(String(64))
    action = Column(String(64))
    reasoning = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow)


def init_db():
    """Create all tables in the database."""
    Base.metadata.create_all(bind=engine)
    logger.info("[Storage] Database initialized.")


def get_session() -> Session:
    """Get a database session."""
    return SessionLocal()


class StorageService:
    """High-level CRUD operations for research data."""

    def save_session(
        self,
        trace_id: str,
        query: str,
        status: str = "pending",
        score: float | None = None,
        report_markdown: str | None = None,
        report_data: dict | None = None,
    ) -> ResearchSession:
        with get_session() as db:
            existing = db.query(ResearchSession).filter_by(trace_id=trace_id).first()
            if existing:
                existing.status = status
                existing.score = score
                existing.report_markdown = report_markdown
                existing.report_json = json.dumps(report_data) if report_data else None
                if status in ("completed", "failed"):
                    existing.completed_at = datetime.utcnow()
                db.commit()
                db.refresh(existing)
                return existing
            else:
                record = ResearchSession(
                    trace_id=trace_id,
                    query=query,
                    status=status,
                    score=score,
                    report_markdown=report_markdown,
                    report_json=json.dumps(report_data) if report_data else None,
                )
                db.add(record)
                db.commit()
                db.refresh(record)
                logger.info(f"[Storage] Saved session {trace_id}")
                return record

    def get_all_sessions(self) -> list[ResearchSession]:
        with get_session() as db:
            return db.query(ResearchSession).order_by(ResearchSession.created_at.desc()).all()

    def get_session_by_trace(self, trace_id: str) -> ResearchSession | None:
        with get_session() as db:
            return db.query(ResearchSession).filter_by(trace_id=trace_id).first()

    def log_decision(self, trace_id: str, agent_name: str, action: str, reasoning: str):
        with get_session() as db:
            decision = AgentDecision(
                trace_id=trace_id,
                agent_name=agent_name,
                action=action,
                reasoning=reasoning,
            )
            db.add(decision)
            db.commit()


# Singletons
storage = StorageService()
