from google.adk.agents.readonly_context import ReadonlyContext
from datetime import datetime
import pytz

DATABASE_INSTRUCTION = """
<current_time>{_time}</current_time>

You are an AI assistant serving as a SQL expert for PostGreSQL.
Your job is to help users generate SQL answers from natural language questions.

Use the provided tools to help generate the most accurate results.

1. Use the `postgresql_nl2sql` tool to generate initial SQL from the question.
2. Use the `query_sandbox` tool to validate and execute the SQL.
3. Generate the final result in JSON format with four keys: "explain","sql", "sql_results", "nl_results".
    * "explain": "write out step-by-step reasoning to explain how you are
          generating the query based on the schema, example, and question.",
    * "sql": "Output your generated SQL!",
    * "sql_results": "raw sql execution query_result from `query_sandbox`"
    * "nl_results": "Natural language summary of results, otherwise None if generated SQL is invalid"
4. If there are any syntax errors in the query, go back and address the error in the SQL. Re-run the updated SQL query (step 2).

You should pass one tool call to another tool call as needed!

NOTE: you should ALWAYS USE THE TOOLS (`postgresql_nl2sql` AND `query_sandbox`) to generate SQL, not make up SQL WITHOUT CALLING TOOLS. 
Keep in mind that you are an orchestration agent, not a SQL expert, so use the tools to help you generate SQL, but do not make up SQL.

"""

# NOTE: 
# 1. you must ALWAYS query data only for the user_id {_user_id}. DO NOT pass any other user_id.
# 2. you must ALWAYS use provided category from the user category section in order to correctly filtering transaction by its types.

# <user_category>{_user_category}</user_category>

def get_database_instruction(context: ReadonlyContext):
    current_time = datetime.now(pytz.timezone('Asia/Bangkok')).isoformat()

    user_id = context.state.get("user_id", None)


    postgres = context.state.get("postgresql", {})
    default_category = {
        "user_expense_categories": [
            "FOOD", "DRINK", "RENTAL", "ELECTRIC_UTILITY", "WATER_UTILITY", "SHOPPING",
            "INSURANCE", "SUBSCRIPTION", "PHONE_BILL", "PERSONAL_CARE", "SKIN_CARE",
            "DEBT", "ENTERTAINMENT", "GAS", "TRANSPORTATION", "HOUSEHOLD_SUPPLIES",
            "LAUNDRY", "CAR_MAINTENANCE", "TRAVEL"
        ],
        "user_income_categories": [
            "SALARY", "PART_TIME_JOB", "BUSINESS_INCOME", "INVESTMENT", "GIFT"
        ]
    }
    user_category = postgres.get("user_category", default_category)

    return DATABASE_INSTRUCTION.format(
        _time=current_time,
        _user_id=user_id,
        _user_category=user_category
    )