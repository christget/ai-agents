import logging
from datetime import datetime
import pytz

from google import genai
from google.genai import types
from google.adk.tools.tool_context import ToolContext


from financial_agent.config.settings import settings
from financial_agent.sub_agents.recorder.utils import get_dynamic_financial_schema

logger = logging.getLogger(__name__)

client = genai.Client(api_key=settings.GEMINI_API_KEY)

async def create_json_output(question: str, tool_context: ToolContext):

    user_id = tool_context.state['user_id']
    if not user_id:
        logger.warning("No user_id found in the state")
        return "N/A"
    
    financial_schema = await get_dynamic_financial_schema(user_id)
    current_time = datetime.now(pytz.timezone('Asia/Bangkok'))

    config = types.GenerateContentConfig(
            temperature=0.2,
            system_instruction=f"<current_time>{current_time}</current_time>",
            response_mime_type="application/json",
            response_schema= financial_schema # Use the dynamic model here
        )

    try:
        response = client.models.generate_content(
                model=settings.GEMINI_MODEL,
                contents=question,
                config=config
            )
        if response.candidates[0].finish_reason.name != "STOP":
                logger.warning(f"Gemini response stopped for reason: {response.candidates[0].finish_reason.name}")
                return "N/A"
        logger.info(f"Successfully generated financial structure output: {response.text}")
        return response.text
    except Exception as e:
            logger.error(f"An unexpected error occurred: {e}")
            return "N/A"
        


    
