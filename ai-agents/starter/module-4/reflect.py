"""Write, review, rewrite: Front Desk drafts an email, checks it (in code and with the model), and revises."""
import json
import os
import re
import sys

import ollama

MODEL = os.environ.get("MODEL", "qwen3:4b-instruct")

FACTS = """Parent: Kwame Osei. Children: Ama (Year 10), Kofi (Year 7).
Free trial for Ama: maths, session M4, Wednesday 5:30 pm with Priya Nair.
Ama's science (S2) is only on Mondays, which they can't do. Kofi's Year 7 English (E2, Tuesday 5:30 pm) is full.
The first lesson is a free trial. A term of small-group lessons is $450 per subject per child; brothers and sisters get 10% off.
Phone (02) 9630 4471."""

WRITER = "You are Front Desk at Brightside Tutoring. Write a short, warm email to the parent from these facts only."

REVIEWER = """You review emails to parents for Brightside Tutoring. Judge only:
1. Is it warm and easy to read for a busy parent?
2. Does it offer a next step for each thing that couldn't be booked (like a waitlist or another day)?
3. Does it ask the parent to reply to confirm the trial?
Reply in JSON: {"ok": true or false, "fixes": ["each change to make"]}"""


def code_checks(email):
    """Things code can check for certain, so we don't ask the model."""
    problems = []
    if len(email.split()) > 150:
        problems.append(f"Cut it to 150 words or fewer (it has {len(email.split())}).")
    for must in ["M4", "Wednesday", "5:30", "free"]:
        if must.lower() not in email.lower():
            problems.append(f"Mention {must!r}.")
    if re.search(r"\$\s?\d", email) and "$450" not in email:
        problems.append("The only price you may give is $450 per subject per child for a term.")
    return problems


messages = [{"role": "system", "content": WRITER}, {"role": "user", "content": FACTS}]
for round_ in range(1, 4):
    email = ollama.chat(model=MODEL, messages=messages, options={"temperature": 0})["message"]["content"]
    problems = code_checks(email)
    review = json.loads(ollama.chat(model=MODEL, format="json", options={"temperature": 0}, messages=[
        {"role": "system", "content": REVIEWER}, {"role": "user", "content": email}])["message"]["content"])
    fixes = problems + ([] if review.get("ok") else review.get("fixes", []))
    print(f"--- Draft {round_} ({len(email.split())} words)\n{email}\n\nFixes: {fixes or 'none'}\n")
    if not fixes:
        break
    messages += [{"role": "assistant", "content": email},
                 {"role": "user", "content": "Rewrite the email with these changes:\n- " + "\n- ".join(fixes)}]
else:
    print("Still not right after 3 drafts: send it to a person to finish.")
