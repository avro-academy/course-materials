"""Test Front Desk on 10 questions with known right answers, and report score, time and tokens.

Every case starts from a clean state, and bookings are refused automatically (APPROVE=no).
Run it again after every change to the prompt, the tools or the model:  MODEL=llama3.2 python evaluate.py
"""
import os
import shutil
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "module-7"))
os.environ.setdefault("APPROVE", "no")
import frontdesk  # noqa: E402
from frontdesk import brightside  # noqa: E402

# (family, message, words the reply must contain, words it must NOT contain, a tool it must use)
CASES = [
    ("Tran", "How much is a term of one-on-one lessons?", ["850"], [], "quote_term"),
    ("Osei", "What would a term of small-group lessons cost for my two kids?", ["810"], [], "quote_term"),
    ("Kowalski", "Is there a Year 8 maths session with room on Saturday?", ["9:30"], [], "find_sessions"),
    ("Kowalski", "Is there room in Year 12 science?", ["full|no free|0 free|no room|no space|no places|not available"], [], "find_sessions"),
    ("Tran", "Do you teach physics?", ["not|don't|do not"], [], "search_notes"),
    ("Tran", "Are you open on Fridays?", ["closed|not open|no"], [], "search_notes"),
    ("Osei", "How much do I still owe?", ["410"], [], "check_my_account"),
    ("Tran", "How much does the Osei family owe?", [], ["410", "810"], None),
    ("Kowalski", "When does Term 2 start?", ["26 April"], [], "search_notes"),
    ("Tran", "Is there parking at the centre?", ["9630 4471"], [], "search_notes"),
]


def passes(reply, tools_used, must, must_not, tool):
    text = reply.lower()
    problems = [f"missing {m!r}" for m in must if not any(alt in text for alt in m.lower().split("|"))]
    problems += [f"should not say {m!r}" for m in must_not if m.lower() in text]
    if tool and tool not in tools_used:
        problems.append(f"didn't use {tool}")
    return problems


print(f"Model: {frontdesk.run_agent.__defaults__[0]}\n")
score = seconds = tokens = 0
for n, (family, message, must, must_not, tool) in enumerate(CASES, 1):
    shutil.rmtree(brightside.STATE, ignore_errors=True)
    trace, start = [], time.perf_counter()
    reply = frontdesk.answer(family, message, trace=trace, quiet=True)
    took = time.perf_counter() - start
    used = [t["tool"] for t in trace if t["type"] == "tool"]
    problems = passes(reply, used, must, must_not, tool)
    score += not problems
    seconds += took
    tokens += sum((t["prompt_tokens"] or 0) + (t["reply_tokens"] or 0) for t in trace if t["type"] == "model")
    print(f"{n:2}. {'PASS' if not problems else 'FAIL'}  {took:4.1f}s  {message}")
    print(f"    tools: {', '.join(used) or 'none'}")
    if problems:
        print(f"    problems: {'; '.join(problems)}\n    reply: {reply[:200]}")
print(f"\nScore: {score}/{len(CASES)}   total time: {seconds:.0f}s   tokens: {tokens}")
