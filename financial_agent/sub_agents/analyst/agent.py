from google.adk.agents import Agent
from google.adk.agents.callback_context import CallbackContext
from google.adk.tools import load_artifacts

from financial_agent.config.settings import settings
from financial_agent.sub_agents.analyst.prompt import get_analyst_instruction
from financial_agent.sub_agents.analyst.tools import call_db_agent, call_ds_agent

def setup_database_schema(callback_context: CallbackContext):
    if "postgresql" in callback_context.state:
        schema = callback_context.state["postgresql"]["schema"]

        callback_context._invocation_context.agent.instruction = (
            get_analyst_instruction()
            + f"""<SCHEMA>The database schema of the relevent data: {schema}</SCHEMA>"""
        )

financial_analyst = Agent(
    model=settings.GEMINI_MODEL,
    name="financial_analyst_agent",
    description="This agent acts as the financial analyst. It reads the user financial log to answer questions, provide summaries, and create visualizations.",
    instruction=get_analyst_instruction,
    tools=[call_ds_agent, call_db_agent, load_artifacts],
    disallow_transfer_to_parent=True,
    disallow_transfer_to_peers=True,
)