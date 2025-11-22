import logging
import asyncio 

from google import genai
from google.genai import types
from google.adk.tools.tool_context import ToolContext

from financial_agent.config.settings import settings
from financial_agent.services.postgres_service import DatabaseService

logger = logging.getLogger(__name__)

llm_client = genai.Client(api_key=settings.GEMINI_API_KEY)
MAX_NUM_ROWS = 10000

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


async def get_database_schema() -> str:
    """Retrieves the database schema."""

    pg_service = await get_pg_service()
    if not pg_service:
        logger.error("Postgres service could not be initialized. Falling back to default schema.")
        raise

    schema = await pg_service.get_schema()

    return schema

async def query_sandbox(
    sql_query: str,
    tool_context: ToolContext,
) -> str:
    """
    executes SQL against the PostgreSQL database, and returns the result.
    """
    logger.info("query_sandbox - SQL script: %s", sql_query)

    pg_service = await get_pg_service()
    if not pg_service:
        logger.error("Postgres service could not be initialized. Falling back to default schema.")
        raise

    if not sql_query:
        return "N/A"

    # Execute the SQL query
    try:
        result = await pg_service.run_custom_script(sql_query)
        logger.info("SQL query execution result: %s", result)

        if result:
            return f"Query executed successfully. Here is the result:\n{result}"
        else:
            return "Query executed successfully, but returned no results."

    except Exception as e:
        logger.error("Error executing SQL query '%s': %s", sql_query, e)
        return f"I encountered an error while executing the SQL query: {e}"

async def postgresql_nl2sql(question: str, tool_context: ToolContext,) -> str:
    """Generates a SQL query from a natural language question.

    Args:
        question (str): Natural language question.
        tool_context (ToolContext): The tool context to use for generating the
            SQL query.

    Returns:
        str: An SQL statement to answer this question.
    """
    logger.info("postgresql_nl2sql - question: %s", question)

    prompt_template = """
You are a PostgreSQL expert. Your task is to generate a single, syntactically correct PostgreSQL query based on the user's question and the provided database schema.

**Guidelines:**

* **Dialect:** The query *must* be in the PostgreSQL dialect.
* **Table Referencing:**
    * Refer to tables using their fully qualified names: `schema_name."table_name"`. For example: `public."employees"`.
    * Always use double quotes around identifiers (schema, table, and column names) to ensure case-sensitivity is respected, matching the schema *exactly* as provided.
* **Column Usage:**
    * Use *only* the column names specified in the provided schema.
    * Do *not* invent or use any column names not listed.
* **Joins:**
    * Join as few tables as possible to answer the question.
    * When joining, ensure the join columns are of the same data type.
* **Aggregations:**
    * If using aggregate functions (e.G., `COUNT`, `SUM`, `AVG`), you *must* include all non-aggregated columns from the `SELECT` list in the `GROUP BY` clause.
* **Filtering:**
    * Use the `WHERE` clause to filter rows *before* aggregation.
    * Use the `HAVING` clause to filter groups *after* aggregation.
    * Apply filters intelligently based on the user's question to make the query efficient.
* **Row Limit:**
    * The final query must return *at most* `{MAX_NUM_ROWS}` rows.
    * You *must* append a `LIMIT {MAX_NUM_ROWS}` clause to the end of the query.
* **Output Format:**
    * Return *only* the final, complete SQL query wrap with markdown code block formatting (e.g., ```sql).
    * Do not include any explanatory text, or comments.

**User Context & Security:**

* You are generating this query on behalf of a *specific user*.
* The user's ID is: **`{USER_ID}`**
* If the user's question implies filtering by "me", "my", or "I", or if the query involves tables that contain user-specific data (like `orders`, `transactions`, `profiles`, etc.), you **must** add a `WHERE` clause to filter by this `user_id`.
* Example: `WHERE "user_id" = '{USER_ID}'`
* Only apply this filter to tables that actually contain a `user_id` column or a related key. Do not add it to generic dimension tables (e.g., `products`) unless the question implies it.
* For transaction category, in order to get the correct data, only use the provided user category to filter your query related to transaction.

**Schema:**

The database structure is defined by the following schemas:

```
{SCHEMA}
```

**User Category:**

use these categories to correctly filter transaction type with your query

```
{USER_CATEGORY}
```

**Natural language question:**

```
{QUESTION}
```

**Think Step-by-Step:** Carefully consider the schema, question, guidelines, and
best practices outlined above to generate the correct PostgreSQL.

   """

    schema = tool_context.state["postgresql"]["schema"]
    user_id = tool_context.state["user_id"]
    user_category = tool_context.state["postgresql"]["user_category"]

    prompt = prompt_template.format(
        MAX_NUM_ROWS=MAX_NUM_ROWS, SCHEMA=schema, QUESTION=question, USER_ID=user_id, USER_CATEGORY=user_category
    )

    response = llm_client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config={"temperature": 0.1},
    )

    sql = response.text
    if sql:
        sql = sql.replace("```sql", "").replace("```", "").strip()

    logger.debug("bigquery_nl2sql - sql:\n%s", sql)

    tool_context.state["sql_query"] = sql

    return sql