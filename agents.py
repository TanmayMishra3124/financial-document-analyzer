import os
from dotenv import load_dotenv
load_dotenv()

from crewai import Agent, LLM
from tools import search_tool, FinancialDocumentTool

os.environ["GEMINI_API_KEY"] = os.environ.get("GEMINI_API_KEY", "")

llm = LLM(
    model="gemini/gemini-2.0-flash-lite",
    temperature=0.7
)

financial_analyst = Agent(
    role="Financial Analyst",
    goal="Extract financial metrics for query: {query}",
    verbose=True,
    backstory="Factual, data-driven financial expert.",
    tools=[FinancialDocumentTool.read_data_tool],
    llm=llm,
    max_iter=2,
    max_rpm=10,
    allow_delegation=False
)

verifier = Agent(
    role="Document Verifier",
    goal="Verify document contains valid financial data.",
    verbose=True,
    backstory="Compliance officer checking text authenticity.",
    tools=[FinancialDocumentTool.read_data_tool],
    llm=llm,
    max_iter=2,
    allow_delegation=False
)

investment_advisor = Agent(
    role="Investment Advisor",
    goal="Provide investment strategies based on findings.",
    verbose=True,
    backstory="Conservative, factual investment advisor.",
    llm=llm,
    max_iter=2,
    allow_delegation=False
)

risk_assessor = Agent(
    role="Risk Assessor",
    goal="Formulate risk models tied to the data.",
    verbose=True,
    backstory="Quantitative risk specialist.",
    llm=llm,
    max_iter=2,
    allow_delegation=False
)
