import logging
from pydantic import BaseModel
from google.adk.agents.readonly_context import ReadonlyContext

from financial_agent.models.structure_output import FinancialRecord, SpendingCategory, IncomeCategory
from financial_agent.models.custom_structure_output import (
    create_dynamic_category_enum,
    create_dynamic_financial_record_model
)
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

async def get_dynamic_financial_schema(user_id: str) -> type[BaseModel]:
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
        
        if not pg_service:
            logger.error("Postgres service could not be initialized. Falling back to default schema.")
            return FinancialRecord

        spending_category_names = []
        income_category_names = []
        
        categories_data = await pg_service.get_categories(user_id)
        
        for cat in categories_data:
            if cat["category_type"] == "expense":
                spending_category_names.append(cat["category_name"])
            elif cat["category_type"] == "income":
                income_category_names.append(cat["category_name"])

        DynamicSpendingCategory = create_dynamic_category_enum(
            "DynamicSpendingCategory", spending_category_names, SpendingCategory
        )
        DynamicIncomeCategory = create_dynamic_category_enum(
            "DynamicIncomeCategory", income_category_names, IncomeCategory
        )

        DynamicFinancialRecord = create_dynamic_financial_record_model(
            DynamicSpendingCategory, DynamicIncomeCategory
        )
        
        logger.info(f"Successfully generated dynamic schema for user {user_id}")
        return DynamicFinancialRecord

    except Exception as e:
        logger.error(f"Error building dynamic schema for user={user_id}: {e}", exc_info=True)
        return FinancialRecord