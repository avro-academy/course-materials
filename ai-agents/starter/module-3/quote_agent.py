"""The fix: do the sums in code. quote_term() works out prices, so the model only has to pick the inputs."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from loop import run_agent  # noqa: E402
from tools import find_sessions, quote_term, search_notes  # noqa: E402

SYSTEM = """You are Front Desk, the assistant for Brightside Tutoring.
Answer only from what the tools return. Search the notes for policies, subjects and dates,
check the timetable for sessions, and always use quote_term for prices: never do sums yourself.
If a question has several parts, use a tool for each part. Say where each fact comes from.
If the tools don't answer it, say you don't know and give the phone number (02) 9630 4471."""

question = " ".join(sys.argv[1:]) or input("Ask Front Desk: ")
messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": question}]
print("\n" + str(run_agent(messages, tools=[search_notes, find_sessions, quote_term])))
