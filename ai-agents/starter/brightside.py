"""Brightside Tutoring's pretend systems: notes, timetable, bookings, accounts and memory.

The agents in this course call these functions as tools. Nothing here uses AI:
it's ordinary Python, so the rules (like "never book a full class") are always kept.
Anything the agents change is saved in the state/ folder. Delete that folder to start again.
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
STATE = HERE / "state"


def _load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def _state(name, default):
    path = STATE / name
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default


def _save_state(name, value):
    STATE.mkdir(exist_ok=True)
    (STATE / name).write_text(json.dumps(value, indent=1), encoding="utf-8")


# ---------- notes ----------

def note_chunks(folder=DATA / "notes"):
    """Split every note into sections (one per heading), so search returns short, focused text."""
    chunks = []
    for path in sorted(Path(folder).glob("*.md")):
        title, part = path.stem, []
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.startswith("#") and part:
                chunks.append({"source": path.name, "title": title, "text": "\n".join(part).strip()})
                part = []
            if line.startswith("#"):
                title = line.lstrip("# ").strip()
            part.append(line)
        if part:
            chunks.append({"source": path.name, "title": title, "text": "\n".join(part).strip()})
    return chunks


STOP = set("a an the and or of to in on for is are be do does what when how who can i we you our my it at by with "
           "there this that if your from as much many any".split())


def _words(text):
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP]


def search(query, k=2, folder=DATA / "notes"):
    """Keyword search: score each section by how many of the query's words it contains."""
    q = set(_words(query))
    scored = []
    for c in note_chunks(folder):
        words = _words(c["title"] + " " + c["text"])
        score = sum(1 for w in q if w in words) + 0.5 * sum(1 for w in q if w in _words(c["title"]))
        if score:
            scored.append((score, c))
    scored.sort(key=lambda s: -s[0])
    return [c for _, c in scored[:k]]


# ---------- timetable and bookings ----------

def sessions():
    """Every session in the timetable, with free places worked out from the bookings made so far."""
    booked = _state("bookings.json", [])
    out = []
    for s in _load("timetable.json")["sessions"]:
        taken = s["taken"] + sum(1 for b in booked if b["session"] == s["id"])
        out.append({**s, "free": s["places"] - taken})
    return out


def in_years(years, year):
    low, high = (int(x) for x in years.split("-"))
    return low <= year <= high


def describe(s):
    return (f"{s['id']}: {s['subject']} Years {s['years']}, {s['day'].title()} {s['time']} "
            f"with {s['tutor']}, {s['free']} free place{'' if s['free'] == 1 else 's'}")


def bookings():
    return _state("bookings.json", [])


def add_booking(student, year, session_id, kind="free trial"):
    """Save a booking. Checks the rules in code and returns what happened, in words."""
    match = [s for s in sessions() if s["id"] == session_id.upper().strip()]
    if not match:
        return f"Not booked: there is no session {session_id}."
    s = match[0]
    if s["free"] < 1:
        return f"Not booked: session {s['id']} is full."
    if not in_years(s["years"], year):
        return f"Not booked: session {s['id']} is for Years {s['years']}, not Year {year}."
    all_b = bookings()
    if any(b["student"].lower() == student.lower() and b["session"] == s["id"] for b in all_b):
        return f"Not booked: {student} is already booked into {s['id']}."
    all_b.append({"student": student, "year": year, "session": s["id"], "type": kind})
    _save_state("bookings.json", all_b)
    return f"Booked {student} (Year {year}) into {describe({**s, 'free': s['free'] - 1})}. Type: {kind}."


# ---------- accounts ----------

def family(name):
    for f in _load("accounts.json")["families"]:
        if name.lower() in (f["family"].lower(), f["parent"].lower()) or name.lower() in f["parent"].lower():
            return f
    return None


# ---------- memory ----------

def memories(family_name):
    return _state("memory.json", {}).get(family_name.lower(), [])


def remember(family_name, fact):
    all_m = _state("memory.json", {})
    facts = all_m.setdefault(family_name.lower(), [])
    if fact not in facts:
        facts.append(fact)
    _save_state("memory.json", all_m)
    return facts


def forget(family_name, number):
    """Remove fact number `number` (counting from 1). Returns the facts left."""
    all_m = _state("memory.json", {})
    facts = all_m.get(family_name.lower(), [])
    if 1 <= number <= len(facts):
        facts.pop(number - 1)
    _save_state("memory.json", all_m)
    return facts
