"""Front Desk without tools: a plain chat reply. Watch what it does with a question it can't know."""
import os
import sys

import ollama

MODEL = os.environ.get("MODEL", "qwen3:4b-instruct")
question = " ".join(sys.argv[1:]) or input("Ask Front Desk: ")

response = ollama.chat(model=MODEL, options={"temperature": 0}, messages=[
    {"role": "system", "content": "You are Front Desk, the assistant for Brightside Tutoring in Parramatta. "
                                  "Answer parents' questions in two or three sentences."},
    {"role": "user", "content": question},
])
print(response["message"]["content"])
