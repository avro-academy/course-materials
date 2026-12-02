"""Agentic RAG: search is a tool, so the agent decides what to search for, and can search again."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from loop import run_agent  # noqa: E402
from tools import find_sessions, search_notes  # noqa: E402

SYSTEM = """You are Front Desk, the assistant for Brightside Tutoring.
Answer only from what the tools return. Search the notes for prices, policies, subjects and dates,
and check the timetable for sessions. If a question has several parts, search for each part.
Say which note each fact comes from, like (prices.md).
If the notes don't answer it, say you don't know and give the phone number (02) 9630 4471."""

question = " ".join(sys.argv[1:]) or input("Ask Front Desk: ")
messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": question}]
print("\n" + str(run_agent(messages, tools=[search_notes, find_sessions])))
