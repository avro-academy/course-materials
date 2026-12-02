"""A small team: a coordinator splits the message and hands each part to the right specialist agent."""
import json
import os
import sys
from pathlib import Path

import ollama

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from loop import run_agent  # noqa: E402
from tools import check_account, find_sessions, quote_term, search_notes  # noqa: E402

MODEL = os.environ.get("MODEL", "qwen3:4b-instruct")

AGENTS = {
    "front_desk": {
        "tools": [search_notes, find_sessions, quote_term],
        "prompt": "You are Front Desk at Brightside Tutoring. You handle timetables, trials, prices for new "
                  "enrolments, policies and dates. Use the tools; never guess. Answer in 2 or 3 sentences.",
    },
    "billing": {
        "tools": [check_account, search_notes],
        "prompt": "You are Billing at Brightside Tutoring. You handle a family's invoices, what they owe, payments "
                  "and refunds. Use check_account for amounts and search_notes for the refund policy. "
                  "Never share one family's account with another. Answer in 2 or 3 sentences.",
    },
}

COORDINATOR = """You are the coordinator for Brightside Tutoring's assistants. Split the parent's message into
separate requests and give each to one agent:
- front_desk: timetables, free places, trial lessons, prices for new enrolments, policies, term dates
- billing: the family's own invoices, money owed, payments, refunds
- person: complaints, anything urgent, or anything neither agent can do
Write each task so the agent can do it alone: include names, years and subjects. Reply in JSON."""

SCHEMA = {"type": "object", "properties": {"handoffs": {"type": "array", "items": {
    "type": "object",
    "properties": {"agent": {"type": "string", "enum": ["front_desk", "billing", "person"]},
                   "task": {"type": "string"}},
    "required": ["agent", "task"]}}}, "required": ["handoffs"]}


def say(who, text):
    print(f"[{who}] {text}\n")


message = " ".join(sys.argv[1:]) or input("Parent's message: ")
say("parent", message)

plan = json.loads(ollama.chat(model=MODEL, format=SCHEMA, options={"temperature": 0}, messages=[
    {"role": "system", "content": COORDINATOR}, {"role": "user", "content": message}])["message"]["content"])

answers = []
for h in plan["handoffs"]:
    say("coordinator", f"-> {h['agent']}: {h['task']}")
    if h["agent"] == "person":
        answers.append(f"(Passed to a staff member: {h['task']})")
        continue
    agent = AGENTS[h["agent"]]
    reply = run_agent([{"role": "system", "content": agent["prompt"]}, {"role": "user", "content": h["task"]}],
                      tools=agent["tools"], model=MODEL)
    say(h["agent"], reply)
    answers.append(f"{h['agent']}: {reply}")

final = ollama.chat(model=MODEL, options={"temperature": 0}, messages=[
    {"role": "system", "content": "You are Brightside Tutoring's front desk. Combine the team's answers into one "
                                  "short, friendly reply to the parent. Don't add facts that aren't in the answers."},
    {"role": "user", "content": f"PARENT: {message}\n\nTEAM ANSWERS:\n" + "\n\n".join(answers)}])
say("reply to parent", final["message"]["content"])
