
from datetime import datetime
import os

from google.adk.agents import Agent
from google.adk.tools import google_search
from google.adk.tools.agent_tool import AgentTool
from google.adk.agents import Agent
from google.adk.runners import Runner
from google.adk.artifacts import InMemoryArtifactService # Or GcsArtifactService
from google.adk.agents import LlmAgent
from google.adk.sessions import InMemorySessionService
import google.genai.types as types
from google.adk.agents.callback_context import CallbackContext # Or ToolContext
from google.adk.tools import FunctionTool
from dotenv import load_dotenv
from ..embedding import query_documents, generate_response

# Load environment variables
load_dotenv()

# ----- Example of a Function tool -----
def get_current_date() -> dict:
    """
    Get the current date in the format YYYY-MM-DD
    """
    return {"current_date": datetime.now().strftime("%Y-%m-%d")}

search_agent = Agent(
    model="gemini-2.5-flash",
    name="search_agent",
    instruction="""
    You're a specialist in Google Search.
    """,
    tools=[google_search],
)
search_tool = AgentTool(search_agent)

def analyse_resume(user: str) -> dict:
    """
    Analyse a document for the user in the request.
    
    Args:
        user(str): The user requesting the analysis.
        
    Returns:
        Dictionary containing the analysis results
    """
    question = f"Analyse the CV of {user} and provide insights on their skills, experience, and suitability for various job roles."
    relevant_chunks = query_documents(question)
    results = generate_response(question, relevant_chunks)
    
    return {
        "question": question,
        "analysis": results
    }
    
analysis_resume_tool = FunctionTool(func=analyse_resume)

