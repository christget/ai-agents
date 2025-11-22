import logging
import json
import asyncpg
from datetime import date, datetime, time
from decimal import Decimal
from typing import Optional, Dict, Any, List, AsyncIterator, Union
from contextlib import asynccontextmanager

from financial_agent.config.settings import settings

logger = logging.getLogger(__name__)

class DatabaseService:
    """Manages the asyncpg connection pool."""
    
    def __init__(self):
        self.db_settings = dict(
            host=settings.PGHOST,
            database=settings.PGDATABASE,
            user=settings.PGUSER,
            password=settings.PGPASSWORD,
            port=settings.PGPORT
        )
        self._pool: Optional[asyncpg.Pool] = None

    async def connect(self):
        """Initializes the database connection pool."""
        if not self._pool:
            try:
                self._pool = await asyncpg.create_pool(**self.db_settings)
                print("Database pool created successfully.")
            except Exception as e:
                print(f"Error creating database pool: {e}")
                raise

    async def close(self):
        """Closes the database connection pool."""
        if self._pool:
            await self._pool.close()
            self._pool = None
            print("Database pool closed.")

    @asynccontextmanager
    async def _get_connection(self) -> AsyncIterator[asyncpg.Connection]:
        """
        Provides a connection from the pool using an async context manager.
        """
        if not self._pool:
            raise ConnectionError("Database pool is not initialized. Call connect() first.")
        
        conn: asyncpg.Connection = await self._pool.acquire()
        try:
            yield conn
        finally:
            await self._pool.release(conn)

    async def get_categories(self, user_id: str) -> List[Dict[str, Any]]:
        query = """
        SELECT id, user_id, category_name, category_type, is_custom, is_active, budget
        FROM savewai."UserCategory"
        WHERE user_id = $1
        ORDER BY category_type, category_name;
        """
        async with self._get_connection() as conn:
            try:
                rows = await conn.fetch(query, user_id)
                return [dict(row) for row in rows]
            except Exception as e:
                logger.error(f"Error getting categories for user {user_id}: {e}", exc_info=True)
                return []

# --- Instantiate the service ---
# Your functions will use this global 'db_service' instance
# db_service = DatabaseService()
            
    @staticmethod
    def _record_to_dict(record: asyncpg.Record) -> Dict[str, Any]:
        """Converts asyncpg.Record to a dictionary, handling special types."""
        d = {}
        for key, value in record.items():
            if isinstance(value, (datetime, date, time)):
                d[key] = value.isoformat()
            elif isinstance(value, Decimal):
                d[key] = float(value)
            else:
                d[key] = value
        return d

    async def get_schema(self) -> str:
        """
        Retrieves the schema of the 'savewai' schema in the database and formats it as a string.
        """
        
        query = """
        SELECT table_name, column_name, data_type
        FROM information_schema.columns
        WHERE table_schema = 'savewai'
        ORDER BY table_name, ordinal_position;
        """
        
        schema_info = {}
        
        async with self._get_connection() as conn:
            rows = await conn.fetch(query)
            for row in rows:
                table_name = row['table_name']
                if table_name not in schema_info:
                    schema_info[table_name] = []
                schema_info[table_name].append(f"- {row['column_name']}: {row['data_type']}")

        schema_str = "Schema: savewai\n\n"
        for table_name, columns in sorted(schema_info.items()):
            schema_str += f"Table: {table_name}\n"
            schema_str += "Columns:\n"
            schema_str += "\n".join(columns)
            schema_str += "\n\n"
            
        return schema_str.strip()

    async def run_custom_script(self, sql: str) -> str:
        """
        Executes a custom SQL script. For SELECT queries, it returns a JSON string of the results.
        For other queries, it returns the execution status.
        """

        if ';' in sql.strip().rstrip(';'):
            raise ValueError("Multiple SQL statements are not allowed.")

        async with self._get_connection() as conn:
            if sql.strip().upper().startswith("SELECT"):
                rows = await conn.fetch(sql)
                if not rows:
                    return ""
                
                result_list = [self._record_to_dict(row) for row in rows]
                return json.dumps(result_list, indent=2)
            else:
                status = await conn.execute(sql)
                return status

# async def run_custom_script(user_id: str, sql: str) -> str:
#     """
#     Executes a custom SQL script *securely* within a user-specific transaction.
    
#     This function *requires* the database to have Row-Level Security (RLS)
#     policies enabled that use the 'app.current_user_id' session variable.

#     For SELECT queries, it returns a JSON string of the results.
#     For other queries, it returns the execution status.
#     """

#     if not user_id:
#         logger.error("Security violation attempt: run_custom_script called without a user_id.")
#         raise ValueError("A user_id must be provided for secure execution.")

#     clean_sql = sql.strip()
#     if ';' in clean_sql.rstrip(';'):
#         logger.warning("Attempted multi-statement query: %s", sql)
#         raise ValueError("Multiple SQL statements are not allowed.")

#     if not clean_sql:
#         raise ValueError("SQL query cannot be empty.")

#     async with db_service._get_connection() as conn:
#         async with conn.transaction():
#             try:
#                 await conn.execute("SET LOCAL app.current_user_id = $1", user_id)

#                 if clean_sql.upper().startswith("SELECT"):
#                     rows = await conn.fetch(clean_sql)
#                     if not rows:
#                         return ""
                    
#                     result_list = [dict(row) for row in rows]
                    
#                     return json.dumps(result_list, indent=2, default=str)
#                 else:
#                     status = await conn.execute(clean_sql)
#                     return status

#             except Exception as e:
#                 logger.error("Error during secure SQL execution for user %s: %s", user_id, e)
#                 raise e