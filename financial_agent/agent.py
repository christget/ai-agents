import sys
import logging
from google.adk.agents import Agent
from google.adk.agents.callback_context import CallbackContext

from financial_agent.config.settings import settings
from financial_agent.prompt import get_root_instruction
from financial_agent.sub_agents.recorder.agent import financial_recorder
from financial_agent.sub_agents.analyst.agent import financial_analyst
from financial_agent.sub_agents.database.tools import get_database_schema
from financial_agent.tools import get_user_category

logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s - [%(name)s] - %(message)s',
    stream=sys.stdout,
)

logger = logging.getLogger(__name__)

async def init_state(callback_context: CallbackContext):
    if "user_id" not in callback_context.state:
        logger.info("Initialize agent state")
        callback_context.state["user_id"] = "U3583217441e08fdb7d890e83899e7b39"

    if "postgresql" not in callback_context.state:
        schema =  await get_database_schema()
        callback_context.state["postgresql"] = {}
        callback_context.state["postgresql"]["schema"] = schema
        logger.info("Successfully setup database schema")

    if "user_category" not in callback_context.state:
        user_id = callback_context.state["user_id"]
        user_category = await get_user_category(user_id)
        callback_context.state["postgresql"]["user_category"] = user_category
        logger.info("Successfully setup user category")
        

    return None

root_agent = Agent(
    model=settings.GEMINI_MODEL,
    name="financial_clark",
    description="The router agent to delegate the task to the sub agents.",
    instruction=get_root_instruction,
    sub_agents=[financial_recorder, financial_analyst],
    before_agent_callback=init_state
)