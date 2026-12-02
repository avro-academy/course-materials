"""Agentic RAG with a check: a second model call reviews the answer against what the tools returned."""
import json
import os
import sys
from pathlib import Path

import ollama

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from loop import run_agent  # noqa: E402
from tools import find_sessions, search_notes  # noqa: E402

MODEL = os.environ.get("MODEL", "qwen3:4b-instruct")
SYSTEM = """You are Front Desk, the assistant for Brightside Tutoring.
Answer only from what the tools return. Search the notes for prices, policies, subjects and dates,
and check the timetable for sessions. If a question has several parts, search for each part.
Say which note each fact comes from, like (prices.md).
If the notes don't answer it, say you don't know and give the phone number (02) 9630 4471."""

CHECK = """You check a tutoring centre assistant's answer before a parent sees it.
Below are the question, the facts the assistant looked up, and its answer.
Check every fact and every sum in the answer against the facts. Work out each sum yourself.
Reply in JSON: {"ok": true or false, "problems": ["each wrong or unsupported claim, with the correct value"]}"""


def check(question, facts, answer):
    response = ollama.chat(model=MODEL, format="json", options={"temperature": 0}, messages=[
        {"role": "system", "content": CHECK},
        {"role": "user", "content": f"QUESTION:\n{question}\n\nFACTS:\n{facts}\n\nANSWER:\n{answer}"},
    ])
    return json.loads(response["message"]["content"])


question = " ".join(sys.argv[1:]) or input("Ask Front Desk: ")
messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": question}]
answer = run_agent(messages, tools=[search_notes, find_sessions])

for attempt in range(2):  # at most two fixes, then hand over to a person
    facts = "\n\n".join(m["content"] for m in messages if m["role"] == "tool")
    verdict = check(question, facts, answer)
    print(f"\nDraft {attempt + 1}:\n{answer}\n\nCheck: {json.dumps(verdict)}")
    if verdict.get("ok"):
        break
    messages.append({"role": "user", "content": "A reviewer found problems with your answer:\n- "
                     + "\n- ".join(verdict.get("problems", [])) + "\nSearch again if you need to, then rewrite the answer."})
    answer = run_agent(messages, tools=[search_notes, find_sessions])
else:
    answer = "I'm not sure I've got this right, so a staff member will reply. Or call us on (02) 9630 4471."

print(f"\nFinal answer:\n{answer}")
