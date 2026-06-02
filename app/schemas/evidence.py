from pydantic import BaseModel, Field

class Evidence(BaseModel):
    title: str = Field(description="Title of the source.")
    url: str = Field(description="URL of the source.")
    summary: str = Field(description="Brief summary of the relevant information from this source.")
    source_type: str = Field(description="Type of the source (e.g., 'article', 'paper', 'news', 'blog').")
    relevance_score: float = Field(description="Score indicating relevance to the main query.", ge=0.0, le=1.0)
    markdown_content: str = Field(description="The full scraped or summarized markdown content of the source.")
