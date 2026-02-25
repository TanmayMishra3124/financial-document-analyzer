from crewai import Task
from pydantic import BaseModel, Field

from agents import financial_analyst, verifier, investment_advisor, risk_assessor
from tools import search_tool, FinancialDocumentTool

class AnalysisOutput(BaseModel):
    summary: str = Field(description="Summary of metrics.")
    recommendations: list[str] = Field(description="Data-backed recommendations.")
    risks: list[str] = Field(description="List of risk factors.")

verification = Task(
    description="Verify {path} is a financial report.",
    expected_output="Confirmation string.",
    agent=verifier,
    tools=[FinancialDocumentTool.read_data_tool],
    async_execution=False
)

analyze_financial_document = Task(
    description="Analyze {path} for {query}.",
    expected_output="Summary of financial metrics.",
    agent=financial_analyst,
    tools=[FinancialDocumentTool.read_data_tool],
    async_execution=False,
)

risk_assessment = Task(
    description="Determine risks to answer {query}.",
    expected_output="List of risk factors.",
    agent=risk_assessor,
    async_execution=False,
)

investment_analysis = Task(
    description="Provide recommendations for {query}.",
    expected_output="JSON with summary, recommendations, and risks.",
    agent=investment_advisor,
    output_json=AnalysisOutput,
    async_execution=False,
)