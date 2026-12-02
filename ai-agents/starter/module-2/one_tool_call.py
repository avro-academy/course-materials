"""What a tool call looks like: the model doesn't run anything, it asks us to."""
import json
import os

import ollama

MODEL = os.environ.get("MODEL", "qwen3:4b-instruct")

# A tool described by hand, in the JSON format models are trained on
FIND_SESSIONS = {
    "type": "function",
    "function": {
        "name": "find_sessions",
        "description": "Find timetable sessions for a subject and school year, with free places.",
        "parameters": {
            "type": "object",
            "properties": {
                "subject": {"type": "string", "description": "maths, english or science"},
                "year": {"type": "integer", "description": "the student's school year, 3 to 12"},
            },
            "required": ["subject", "year"],
        },
    },
}

response = ollama.chat(model=MODEL, tools=[FIND_SESSIONS], options={"temperature": 0}, messages=[
    {"role": "user", "content": "Is there a free place in Year 8 maths on Wednesday?"},
])
message = response["message"]
print("Text reply:", repr(message.content))
print("Tool calls:")
for call in message.tool_calls or []:
    print(json.dumps({"name": call.function.name, "arguments": call.function.arguments}, indent=2))
