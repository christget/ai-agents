from google.adk.agents.readonly_context import ReadonlyContext

from datetime import datetime
import pytz

RECORDER_INSTRUCTION="""
<current_time>{_time}</current_time>
ALWAYS execute the `create_json_output` tool first and the format the tool result into the output_schema
"""

def get_recorder_instruction(context: ReadonlyContext):
    current_time = datetime.now(pytz.timezone('Asia/Bangkok')).isoformat()
    return RECORDER_INSTRUCTION.format(
        _time=current_time
    )