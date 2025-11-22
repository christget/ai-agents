from google.adk.agents import Agent
from google.adk.code_executors import BuiltInCodeExecutor

from financial_agent.config.settings import settings
from financial_agent.sub_agents.data_scientist.prompt import get_data_scientist_instruction

data_scientist_agent = Agent(
    model=settings.GEMINI_MODEL,
    name="data_scientist_agent",
    description="This agent acts as the financial analyst. It reads the user financial log to answer questions, provide summaries, and create visualizations.",
    instruction=get_data_scientist_instruction,
    code_executor=BuiltInCodeExecutor()
)