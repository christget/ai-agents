import logging

from google import genai
from google.genai import types
from google.adk.tools.tool_context import ToolContext


from financial_agent.config.settings import settings
from financial_agent.services.postgres_service import DatabaseService

logger = logging.getLogger(__name__)

# Lazy initialization of PostGreSQL client
_pg_service: DatabaseService | None = None

async def get_pg_service() -> DatabaseService | None:
    """
    Gets the singleton service, or initializes it if it's not present.
    This uses a lazy-initializing global pattern.
    """
    global _pg_service
    try:
        if _pg_service:
            return _pg_service

        logger.info("Postgres service not found, attempting to initialize...")
        
        _pg_service = DatabaseService()
        await _pg_service.connect() 

        logger.info("Postgres service initialized successfully.")
        return _pg_service

    except Exception as e:
        logger.error(f"Failed to get or initialize PostgresDatabase: {e}", exc_info=True)
        _pg_service = None 
        return None

async def get_user_category(user_id: str) -> dict:
    """
    This async factory function is called by the ADK at runtime.
    It builds a dynamic Pydantic schema based on the user's categories.
    """
    try:
        if not user_id:
            logger.error("No 'user_id' found in context.state. Falling back to default schema.")
            raise

        pg_service = await get_pg_service()
        if not pg_service:
            logger.error("Postgres service could not be initialized. Falling back to default schema.")
            raise

        spending_category_names = []
        income_category_names = []
        
        categories_data = await pg_service.get_categories(user_id)
        
        for cat in categories_data:
            if cat["category_type"] == "expense":
                spending_category_names.append(cat["category_name"].lower())
            elif cat["category_type"] == "income":
                income_category_names.append(cat["category_name"].lower())

        return {
            "user_expense_categories": spending_category_names,
            "user_income_categories": income_category_names
        }

    except Exception as e:
        logger.error(f"Error building dynamic schema for user={user_id}: {e}", exc_info=True)
        return {}