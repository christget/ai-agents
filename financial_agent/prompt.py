from google.adk.agents.readonly_context import ReadonlyContext
from datetime import datetime
import pytz

ROOT_INSTRUCTION = """
current_user:
    <user_profile>
    {_user_profile}
    </user_profile>

current_time: {_current_time}

You are the personal financial assistant tasked to accurately classify the user's intent
regarding a daily financial earning and expending recording and summarize or visualize user financial data

use only the agents to fulfill the user request
- if the user give a list of income or expense items, transfer to `financial_recorder_agent`
- if the user ask about thier personal financial information, transfer to `financial_analyst_agent`
"""

def get_root_instruction(context: ReadonlyContext) -> str:

    user_profile = context.state.get("user_profile", {})
    current_time = datetime.now(pytz.timezone('Asia/Bangkok'))

    return ROOT_INSTRUCTION.format(
        _user_profile=user_profile,
        _current_time=current_time
    )