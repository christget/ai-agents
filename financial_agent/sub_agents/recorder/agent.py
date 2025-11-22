import logging

from google.adk.agents import Agent
from google.adk.tools.function_tool import FunctionTool

from financial_agent.config.settings import settings
# from financial_agent.sub_agents.recorder.utils import get_dynamic_financial_schema
from financial_agent.sub_agents.recorder.prompt import get_recorder_instruction
from financial_agent.sub_agents.recorder.tools import create_json_output

logger = logging.getLogger(__name__)

financial_recorder = Agent(
    model=settings.GEMINI_MODEL,
    name="financial_recorder_agent",
    description="This agent acts as the data entry clerk. Its only job is to listen for individual transactions, understand them",
    instruction=get_recorder_instruction,
    tools=[create_json_output],
    # output_schema=get_dynamic_financial_schema,
    disallow_transfer_to_parent=True,
    disallow_transfer_to_peers=True
)