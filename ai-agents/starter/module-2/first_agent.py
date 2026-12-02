"""Front Desk's first agent: one tool and the agent loop, written out in full."""
import os
import sys
from pathlib import Path

import ollama

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import brightside  # noqa: E402  (the pretend timetable)

MODEL = os.environ.get("MODEL", "qwen3:4b-instruct")
MAX_STEPS = 5


def find_sessions(subject: str, year: int) -> str:
    """Find timetable sessions for a subject and school year, with free places.

    Args:
        subject: maths, english or science
        year: the student's school year, 3 to 12

    Returns:
        Each matching session: id, day, time, tutor and free places
    """
    found = [s for s in brightside.sessions()
             if s["subject"] == subject.lower() and brightside.in_years(s["years"], int(year))]
    if not found:
        return f"No {subject} sessions for Year {year}."
    return "\n".join(brightside.describe(s) for s in found)


TOOLS = {"find_sessions": find_sessions}

question = " ".join(sys.argv[1:]) or input("Ask Front Desk: ")
messages = [
    {"role": "system", "content": "You are Front Desk, the assistant for Brightside Tutoring. "
                                  "Use the tools to check the timetable. Never guess days, times or places."},
    {"role": "user", "content": question},
]

for step in range(1, MAX_STEPS + 1):
    response = ollama.chat(model=MODEL, messages=messages, tools=list(TOOLS.values()),
                           options={"temperature": 0})
    message = response["message"]
    messages.append(message)                      # 1. remember what the model said

    if not message.get("tool_calls"):             # 2. no tool calls: this is the answer
        print(f"\nAnswer (after {step} model calls):\n{message['content']}")
        break

    for call in message["tool_calls"]:            # 3. run each tool it asked for
        name, args = call["function"]["name"], call["function"]["arguments"]
        result = TOOLS[name](**args)
        print(f"step {step}: {name}({args})\n{result}\n")
        messages.append({"role": "tool", "content": result, "tool_name": name})  # 4. give it the result
else:
    print(f"Gave up after {MAX_STEPS} steps.")
