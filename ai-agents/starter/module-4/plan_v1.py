"""Plan first, then act (version 1): the model writes a plan as JSON, our code runs it, then the model reports back."""
import json
import os
import sys
from pathlib import Path

import ollama

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from tools import find_sessions, quote_term, search_notes  # noqa: E402

MODEL = os.environ.get("MODEL", "qwen3:4b-instruct")
TOOLS = {f.__name__: f for f in (find_sessions, search_notes, quote_term)}

# The shape the plan must have. Ollama makes the model's reply follow it.
PLAN_SCHEMA = {
    "type": "object",
    "properties": {
        "steps": {"type": "array", "items": {
            "type": "object",
            "properties": {
                "why": {"type": "string"},
                "tool": {"type": "string", "enum": list(TOOLS)},
                "arguments": {"type": "object"},
            },
            "required": ["why", "tool", "arguments"],
        }},
    },
    "required": ["steps"],
}

PLANNER = """You plan work for Brightside Tutoring's front desk. Break the task into small steps.
Each step uses one tool:
- find_sessions(subject, year): timetable sessions and free places
- search_notes(query): prices, policies, subjects, opening hours, term dates
- quote_term(students, lesson_type): the price of a term
Only plan; don't answer the task. Reply with JSON."""

task = " ".join(sys.argv[1:]) or input("Task: ")

# 1. Plan
response = ollama.chat(model=MODEL, format=PLAN_SCHEMA, options={"temperature": 0}, messages=[
    {"role": "system", "content": PLANNER}, {"role": "user", "content": task}])
plan = json.loads(response["message"]["content"])["steps"]
print("PLAN")
for n, step in enumerate(plan, 1):
    print(f"{n}. {step['tool']}({step['arguments']})  # {step['why']}")

# 2. Run each step in code
results = []
for n, step in enumerate(plan, 1):
    try:
        result = TOOLS[step["tool"]](**step["arguments"])
    except Exception as error:
        result = f"Error: {error!r}"
    results.append(f"Step {n} {step['tool']}({step['arguments']}):\n{result}")
print("\nRESULTS\n" + "\n\n".join(results))

# 3. Report back from the results
response = ollama.chat(model=MODEL, options={"temperature": 0}, messages=[
    {"role": "system", "content": "You are Front Desk at Brightside Tutoring. Using only these results, "
                                  "write a short reply to the parent. Say plainly if something isn't possible."},
    {"role": "user", "content": f"TASK: {task}\n\nRESULTS:\n" + "\n\n".join(results)}])
print("\nREPLY\n" + response["message"]["content"])
