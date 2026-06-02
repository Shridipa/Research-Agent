from pydantic import BaseModel, Field

class Reference(BaseModel):
    title: str
    url: str
    in_text_citation: str = Field(description="The tag used in text, e.g., '[1]'")

class ResearchReport(BaseModel):
    title: str = Field(description="Professional title of the research report.")
    executive_summary: str = Field(description="High-level summary of the findings.")
    key_findings: list[str] = Field(description="List of the most critical discoveries or facts.")
    context: str = Field(description="Background context setting up the analysis.")
    detailed_analysis: str = Field(description="In-depth analysis answering the core query using evidence.")
    implications: str = Field(description="Business or technical implications of the findings.")
    references: list[Reference] = Field(description="List of validated references.", default_factory=list)
    markdown_report: str = Field(description="The fully formatted markdown document containing all the above.")
