import logging
from google.adk.tools import ToolContext
from google.adk.tools.agent_tool import AgentTool

from financial_agent.sub_agents.data_scientist.agent import data_scientist_agent
from financial_agent.sub_agents.database.agent import database_agent

logger = logging.getLogger(__name__)

async def call_db_agent(question: str, tool_context: ToolContext):
    """Tool to call database (nl2sql) agent."""
    logger.info(
        "\n call_db_agent.query_sandbox:"
    )

    agent_tool = AgentTool(agent=database_agent)
    db_agent_output = await agent_tool.run_async(
        args={"request": question}, tool_context=tool_context
    )
    tool_context.state["db_agent_output"] = db_agent_output
    return db_agent_output

async def call_ds_agent(question: str, tool_context: ToolContext):
    """Tool to call data science (nl2py) agent."""

    if question == "N/A":
        return tool_context.state.get("db_agent_output", "No data available")
    
    input_data = tool_context.state.get("query_result")
    if not input_data:
        input_data = tool_context.state.get("db_agent_output", "No data available")

    question_with_data = f"""
    Question to answer: {question}
    
    Actual data to analyze previous question is already in the following:
    {input_data}
    """

    agent_tool = AgentTool(agent=data_scientist_agent)

    ds_agent_output = await agent_tool.run_async(
        args={"request": question_with_data}, tool_context=tool_context
    )

    tool_context.state["ds_agent_output"] = ds_agent_output
    return ds_agent_output

    
    
