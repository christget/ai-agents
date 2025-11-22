from google.adk.agents import Agent

from financial_agent.config.settings import settings
from financial_agent.sub_agents.database.tools import query_sandbox, postgresql_nl2sql
from financial_agent.sub_agents.database.prompt import get_database_instruction

database_agent = Agent(
    model=settings.GEMINI_MODEL,
    name="database_agent",
    # description="",
    instruction=get_database_instruction,
    tools=[postgresql_nl2sql, query_sandbox]
)