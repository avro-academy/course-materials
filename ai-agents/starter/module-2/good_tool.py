"""The same question with the well designed tool from tools.py."""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from loop import run_agent  # noqa: E402
from tools import find_sessions  # noqa: E402

question = " ".join(sys.argv[1:]) or input("Ask Front Desk: ")
messages = [
    {"role": "system", "content": "You are Front Desk, the assistant for Brightside Tutoring. "
                                  "Use the tools to check the timetable. Never guess days, times or places."},
    {"role": "user", "content": question},
]
trace = []
print(run_agent(messages, tools=[find_sessions], trace=trace))
print("Tokens sent to the model:", sum(t["prompt_tokens"] or 0 for t in trace if t["type"] == "model"))
