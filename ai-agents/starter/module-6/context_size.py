"""How much does the model read? Compare pasting everything into the prompt with looking things up."""
import json
import os
import sys
from pathlib import Path

import ollama

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import brightside  # noqa: E402
from loop import run_agent  # noqa: E402
from tools import find_sessions, quote_term, search_notes  # noqa: E402

MODEL = os.environ.get("MODEL", "qwen3:4b-instruct")
question = " ".join(sys.argv[1:]) or "What is the refund policy if we leave mid-term?"

# A. Everything in the prompt: every note and the whole timetable
everything = "\n\n".join(p.read_text() for p in sorted((brightside.DATA / "notes").glob("*.md")))
everything += "\n\nTIMETABLE:\n" + json.dumps(brightside.sessions())
a = ollama.chat(model=MODEL, options={"temperature": 0}, messages=[
    {"role": "system", "content": "You are Front Desk at Brightside Tutoring. Answer from this information:\n\n" + everything},
    {"role": "user", "content": question}])
print(f"A. Everything in the prompt: {a['prompt_eval_count']} tokens read\n{a['message']['content']}\n")

# B. Look up only what's needed
trace = []
answer = run_agent([{"role": "system", "content": "You are Front Desk at Brightside Tutoring. Use the tools; never guess."},
                    {"role": "user", "content": question}],
                   tools=[search_notes, find_sessions, quote_term], trace=trace, quiet=True)
tokens = sum(t["prompt_tokens"] or 0 for t in trace if t["type"] == "model")
print(f"B. Tools: {tokens} tokens read over {sum(t['type'] == 'model' for t in trace)} model calls\n{answer}")
