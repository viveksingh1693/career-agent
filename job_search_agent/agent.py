
from google.adk.agents import Agent

from .prompt import agent_instruction
from .tools.tools import get_current_date, search_tool, analysis_resume_tool


# Build tools list, filtering out empty/None values
tools = [get_current_date, search_tool,analysis_resume_tool]

analysis_agent = Agent(
    model="gemini-2.5-flash",
    name="search_agent",
    instruction="""
    You're a specialist in Google Search.
    """,
    tools=[analysis_resume_tool],
    )

root_agent = Agent(
    model="gemini-2.5-flash",
    name="software_assistant",
    instruction=agent_instruction,
    tools=tools,
    sub_agents=[analysis_agent]
)