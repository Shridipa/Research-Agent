from pydantic import BaseModel, Field

class Judgment(BaseModel):
    is_good_enough: bool = Field(description="Whether the evidence collected is sufficient to answer the research query.")
    score: float = Field(description="Score between 0.0 and 1.0 indicating evidence quality.", ge=0.0, le=1.0)
    reason: str = Field(description="Reasoning for the assigned score and judgment.")
    missing_information: list[str] = Field(description="List of specific missing details required for a complete answer.", default_factory=list)
    confidence: float = Field(description="Confidence level in the judgment.", ge=0.0, le=1.0)
    source_quality: float = Field(description="Score between 0.0 and 1.0 evaluating the authority of the sources.", ge=0.0, le=1.0)
    freshness_score: float = Field(description="Score evaluating the recency of the information (if applicable).", ge=0.0, le=1.0)
