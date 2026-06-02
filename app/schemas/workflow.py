from pydantic import BaseModel, Field
from typing import Literal

from app.schemas.evidence import Evidence
from app.schemas.judgment import Judgment

class WorkflowState(BaseModel):
    current_step: str = Field(description="Name of the current workflow step.", default="INIT")
    searches_completed: int = Field(description="Number of web searches executed.", default=0)
    pages_scraped: int = Field(description="Number of web pages scraped.", default=0)
    evidence_collected: list[Evidence] = Field(description="List of all collected evidence.", default_factory=list)
    judge_scores: list[Judgment] = Field(description="History of evaluations by the Judge agent.", default_factory=list)
    final_status: Literal["running", "completed", "failed", "pending"] = Field(default="pending")
