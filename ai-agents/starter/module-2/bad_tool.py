"""The same question with a badly designed tool. Compare with first_agent.py."""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from loop import run_agent  # noqa: E402  (the loop from first_agent.py, kept in loop.py)

MODEL = os.environ.get("MODEL", "qwen3:4b-instruct")
DATA = Path(__file__).resolve().parent.parent / "data" / "timetable.json"


def get_data() -> str:
    """Gets data.

    Returns:
        The data
    """
    return DATA.read_text()  # the whole timetable, raw: the model has to work out free places itself


question = " ".join(sys.argv[1:]) or input("Ask Front Desk: ")
messages = [
    {"role": "system", "content": "You are Front Desk, the assistant for Brightside Tutoring. "
                                  "Use the tools to check the timetable. Never guess days, times or places."},
    {"role": "user", "content": question},
]
trace = []
print(run_agent(messages, tools=[get_data], model=MODEL, trace=trace))
print("Tokens sent to the model:", sum(t["prompt_tokens"] or 0 for t in trace if t["type"] == "model"))
