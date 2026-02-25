import os
from dotenv import load_dotenv
load_dotenv()

from crewai.tools import tool

@tool("Search Internet")
def search_tool(query: str) -> str:
    """Search the internet for financial news and context.
    Args:
        query (str): The search query.
    Returns:
        str: Mock search results.
    """
    return f"Search results for {query}: Market is experiencing normal volatility. Tech stocks are stable."

@tool("Read Financial Document")
def read_data_tool(path: str) -> str:
    """Tool to read context from a pdf file.
    Args:
        path (str): Path of the pdf file.
    Returns:
        str: Extracted text from the Financial Document.
    """
    try:
        from pypdf import PdfReader
        if not os.path.exists(path):
            return "File not found."
        reader = PdfReader(path)
        text = ""
        for page in reader.pages:
            extracted = page.extract_text()
            if extracted:
                text += extracted + "\n"
        return text if text else "Empty PDF"
    except Exception as e:
        return f"Error reading PDF: {str(e)}"

class FinancialDocumentTool():
    read_data_tool = read_data_tool