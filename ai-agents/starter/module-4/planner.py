"""Plan first, then act (version 2): the plan is checked in code before anything runs, and sent back if it's wrong."""
import inspect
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
- find_sessions(subject: str, year: int): timetable sessions and free places. year is a number, like 10
- search_notes(query: str): prices, policies, subjects, opening hours, term dates
- quote_term(students: int, lesson_type: str): the price of a term
Only plan; don't answer the task. Reply with JSON."""



def problems_in(plan):
    """Check every step before running anything: known tool, the right arguments, the right types."""
    found = []
    for n, step in enumerate(plan, 1):
        params = inspect.signature(TOOLS[step["tool"]]).parameters
        args = step["arguments"]
        missing = [p for p in params if p not in args]
        extra = [a for a in args if a not in params]
        if missing or extra:
            found.append(f"step {n}: {step['tool']} needs exactly {list(params)}")
        for name, value in args.items():
            if name in params and params[name].annotation is int and not isinstance(value, int):
                found.append(f"step {n}: {name} must be a whole number, not {value!r}")
    return found


task = " ".join(sys.argv[1:]) or input("Task: ")
messages = [{"role": "system", "content": PLANNER}, {"role": "user", "content": task}]

# 1. Plan, check, and replan (at most twice)
for attempt in range(3):
    response = ollama.chat(model=MODEL, format=PLAN_SCHEMA, options={"temperature": 0}, messages=messages)
    plan = json.loads(response["message"]["content"])["steps"]
    print(f"PLAN (attempt {attempt + 1})")
    for n, step in enumerate(plan, 1):
        print(f"{n}. {step['tool']}({step['arguments']})  # {step['why']}")
    problems = problems_in(plan)
    if not problems:
        break
    print("Problems: " + "; ".join(problems) + "\n")
    messages += [response["message"], {"role": "user", "content": "Fix these problems and send the whole plan again:\n- " + "\n- ".join(problems)}]
else:
    sys.exit("Couldn't make a valid plan, so nothing was run. A person needs to take this one.")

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
