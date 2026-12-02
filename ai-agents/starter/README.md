# AI Agents for Beginners: starter files

Starter files for the free Avro Academy course **AI Agents for Beginners** (avro.academy). You build **Brightside Front Desk**, an assistant agent for Brightside Tutoring, a made-up tutoring centre.

## What's here

| Folder or file | What it is |
| --- | --- |
| `brightside.py` | Brightside's pretend systems: notes search, timetable, bookings, accounts, memory. No AI in here. |
| `tools.py` | Front Desk's tools (the functions the model can call) |
| `loop.py` | The agent loop from Module 2, reused by later modules |
| `data/notes/` | Brightside's notes: about, prices, policies, subjects, term dates |
| `data/timetable.json`, `data/accounts.json` | Sessions and family invoices |
| `module-1/` | A model with no tools |
| `module-2/` | One tool call, your first agent loop, good and bad tools |
| `module-3/` | Agentic RAG: search as a tool, checking answers, prices in code, "I don't know" |
| `module-4/` | Planning (two versions) and write, review, rewrite |
| `module-5/team.py` | A coordinator and two specialist agents |
| `module-6/` | Context size and long-term memory (two versions) |
| `module-7/` | The finished Front Desk, approvals, prompt injection, signed receipts |
| `module-8/evaluate.py` | Ten test cases with a score |
| `front-desk-colab.ipynb` | Runs the programs in Google Colab, if your computer is too slow |

Anything the agents change (bookings, memory, receipts) is saved in a `state/` folder. Delete it to start again.

## Set up

1. Install Ollama from ollama.com, then:

   ```
   ollama pull qwen3:4b-instruct
   ollama pull llama3.2
   ```

2. In this folder:

   ```
   python -m venv .venv
   source .venv/bin/activate      # Windows PowerShell: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. Run programs from this folder, for example `python module-2/first_agent.py`. To try another model, set `MODEL` first: `MODEL=llama3.2 python module-2/first_agent.py` (Windows PowerShell: `$env:MODEL="llama3.2"` on its own line first).

Checked with Ollama 0.40.19, the ollama Python library 0.6 and Python 3.13. AI replies differ between computers and versions, so yours won't match the lessons word for word.

## Licence

This course is adapted from Microsoft's [AI Agents for Beginners](https://github.com/microsoft/ai-agents-for-beginners), used under the MIT licence: see `LICENSE-ai-agents-for-beginners.txt`. Avro Academy is not affiliated with or endorsed by Microsoft. The code in this folder was written for Avro Academy.
