"""Create the AI Agents course on avro.academy as a DRAFT (never published here).

    cd ai-agents && python src/upload.py [--update]

Needs AVRO_ACADEMY_API_KEY, and in build/: the cover, cheat sheet PDF and starter zip. Progress is kept in
build/state.json, so a rerun skips what's already there; --update rewrites existing lessons and quizzes.
Lesson sources in src/lessons/ use {{run:NAME}} (a recorded run from src/runs/), {{code:PATH}} (a starter file),
{{colab}} (the notebook link) and {{license}} (the MIT notice). Quiz options are shuffled with a fixed seed.
"""
import hashlib, html, json, os, random, re, sys
import httpx

BASE = "https://avro.academy"
H = {"Authorization": "users API-Key " + os.environ["AVRO_ACADEMY_API_KEY"]}
c = httpx.Client(base_url=BASE, headers=H, timeout=120)
STATE = "build/state.json"
state = json.load(open(STATE)) if os.path.exists(STATE) else {}
COLAB = "https://colab.research.google.com/github/avro-academy/course-materials/blob/main/ai-agents/starter/front-desk-colab.ipynb"
TITLE = "AI Agents for Beginners: Build a Helper That Plans, Acts and Checks Its Work"


def save():
    json.dump(state, open(STATE, "w"), indent=1)


def check(r):
    if r.status_code >= 300:
        print(r.status_code, r.text[:1500]); sys.exit(1)
    return r.json()


def esc(s):
    return html.escape(s, quote=False)


def render(src):
    src = src.replace("{{colab}}", COLAB)
    src = src.replace("{{license}}", esc(open("starter/LICENSE-ai-agents-for-beginners.txt").read().strip()))
    src = re.sub(r"\{\{run:([\w-]+)\}\}",
                 lambda m: f"<pre><code>{esc(open(f'src/runs/{m.group(1)}.txt').read().rstrip())}</code></pre>", src)
    src = re.sub(r"\{\{code:([\w/.-]+)\}\}",
                 lambda m: f"<p><strong>{m.group(1)}</strong></p><pre><code>{esc(open('starter/' + m.group(1)).read().rstrip())}</code></pre>", src)
    assert "{{" not in src, src[src.index("{{"):][:80]
    return src


os.makedirs("build/lessons", exist_ok=True)
for f in os.listdir("src/lessons"):
    open(f"build/lessons/{f}", "w").write(render(open(f"src/lessons/{f}").read()))
if "--render-only" in sys.argv:
    sys.exit("rendered to build/lessons/")

# 1. cover
if "cover" not in state:
    with open("build/ai-agents-cover.jpg", "rb") as f:
        d = check(c.post("/api/media", files={"file": ("ai-agents-cover.jpg", f, "image/jpeg")},
                         data={"_payload": json.dumps({"alt": "AI Agents for Beginners course cover"})}))
    state["cover"] = d["doc"]["id"]; save()
print("cover", state["cover"])

# 2. course (draft)
if "course" not in state:
    body = {
        "title": TITLE,
        "slug": "ai-agents-for-beginners",
        "status": "draft",
        "featured": False,
        "summary": "Learn how AI agents work by building one in plain Python with free local models: tools, planning, memory, teams of agents, and keeping agents safe.",
        "description": open("src/description.html").read(),
        "coverImage": state["cover"],
        "category": 4,
        "level": "beginner",
        "instructorName": "Avro Academy Team",
        "delivery": "self-paced",
        "access": "open",
        "sequential": False,
        "certificateEnabled": True,
        "meta": {"title": "AI Agents for Beginners: Free Course",
                 "description": "Free beginner course: build an AI agent in Python with free local models. Tools, agentic RAG, planning, memory, multi-agent teams, safety and testing. Certificate included."},
    }
    d = check(c.post("/api/courses", json=body))
    state["course"] = d["doc"]["id"]; save()
course = state["course"]
print("course", course)

# 3. downloads
files = {"zip": ("build/AI-Agents-Starter-Files.zip", "application/zip", "AI Agents starter files (ZIP)"),
         "pdf": ("build/AI-Agents-Cheat-Sheet.pdf", "application/pdf", "AI Agents cheat sheet (PDF)")}
for key, (path, mime, title) in files.items():
    if key not in state:
        with open(path, "rb") as f:
            d = check(c.post("/api/course-files", files={"file": (os.path.basename(path), f, mime)},
                             data={"_payload": json.dumps({"title": title, "course": course})}))
        state[key] = {"id": d["doc"]["id"], "filename": d["doc"]["filename"],
                      "sha256": hashlib.sha256(open(path, "rb").read()).hexdigest()}; save()
    print(key, state[key])

# 4. lessons + quizzes
m = json.load(open("src/manifest.json"))
state.setdefault("lessons", {})


def quiz(n):
    rng = random.Random(f"agents-quiz-{n}")
    qs = []
    for q in json.load(open(f"src/quizzes/q{n}.json")):
        opts = [{"text": t, "correct": bool(ok)} for t, ok in q["o"]]
        rng.shuffle(opts)
        qs.append({"question": q["q"], "multiple": bool(q.get("multi")), "explanation": q["exp"], "options": opts})
    return {"passMark": 70, "maxAttempts": 0, "showAnswers": True, "questions": qs}


ATTACH = {"1-3": ["zip", "pdf"], "8-2": ["zip"], "8-3": ["pdf"]}
curriculum = []
for n, mod in enumerate(m["modules"], start=1):
    ids = []
    for key, title, minutes, preview in mod["lessons"]:
        body = {"title": title, "course": course, "type": "text", "durationMinutes": minutes,
                "freePreview": preview, "body": open(f"build/lessons/{key}.html").read(),
                "attachments": [state[a]["id"] for a in ATTACH.get(key, [])]}
        if key not in state["lessons"]:
            slug = "".join(ch if ch.isalnum() else "-" for ch in title.lower())
            body["slug"] = "-".join(p for p in slug.split("-") if p)[:80].strip("-")
            d = check(c.post("/api/course-lessons", json=body))
            state["lessons"][key] = d["doc"]["id"]; save()
        elif "--update" in sys.argv:
            check(c.patch(f"/api/course-lessons/{state['lessons'][key]}", json=body))
        ids.append(state["lessons"][key])
    qkey = f"q{n}"
    body = {"title": "Final quiz" if n == 8 else f"Module {n} quiz", "course": course, "type": "quiz",
            "durationMinutes": 5, "freePreview": False,
            "body": "<p>Answer the questions below. You need 70% to pass, and you can try as many times as you like.</p>",
            "quiz": quiz(n)}
    if qkey not in state["lessons"]:
        body["slug"] = "final-quiz" if n == 8 else f"module-{n}-quiz"
        d = check(c.post("/api/course-lessons", json=body))
        state["lessons"][qkey] = d["doc"]["id"]; save()
    elif "--update" in sys.argv:
        check(c.patch(f"/api/course-lessons/{state['lessons'][qkey]}", json=body))
    ids.append(state["lessons"][qkey])
    curriculum.append({"title": mod["title"], "description": mod["description"], "lessons": ids})

# 5. curriculum (course stays draft)
d = check(c.patch(f"/api/courses/{course}", json={"curriculum": curriculum, "status": "draft"}))
print("curriculum set; status:", d["doc"]["status"], "sections:", len(d["doc"]["curriculum"]))
