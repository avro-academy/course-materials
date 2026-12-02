"""Memory version 2: facts are numbered, and the agent can forget one that is wrong or out of date.

    python memory_agent.py Kowalski "message"
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import brightside  # noqa: E402
from loop import run_agent  # noqa: E402
from tools import find_sessions, forget_fact, quote_term, remember_fact, search_notes  # noqa: E402

family = sys.argv[1] if len(sys.argv) > 1 else input("Family name: ")
message = " ".join(sys.argv[2:]) or input("Message: ")

facts = brightside.memories(family)  # long-term memory, saved in state/memory.json
remembered = "\n".join(f"{n}. {f}" for n, f in enumerate(facts, 1)) or "nothing yet"
system = f"""You are Front Desk at Brightside Tutoring, talking to the {family} family.
What you remember about this family from earlier conversations:
{remembered}
Use what you remember. When the parent tells you something that will matter next time (preferred days,
a child's year or needs), save it with remember_fact.
Only save what the parent actually said. If it replaces a fact above, remove the old one with forget_fact first. Use the tools for timetables, notes and prices; never guess."""

print(f"(Loaded {len(facts)} remembered facts)")
answer = run_agent([{"role": "system", "content": system}, {"role": "user", "content": message}],
                   tools=[search_notes, find_sessions, quote_term, remember_fact, forget_fact])
print("\n" + str(answer))
