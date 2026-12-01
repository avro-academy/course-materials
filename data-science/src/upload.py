"""Create the Data Science course on avro.academy as a DRAFT (never published here).

    cd data-science && python src/upload.py

Needs AVRO_ACADEMY_API_KEY, build/outputs.json and build/charts (from build_notebooks.py),
the cheat sheet PDF, starter zip and cover in build/. Progress is kept in build/state.json,
so a rerun skips what's already there. Lesson bodies are rendered from src/lessons/*.html:
{{cell:KEY|alt}} = that notebook cell's code and its real output, {{colab:N}} = notebook link.
"""
import hashlib, html, io, json, os, random, re, sys
import httpx
from PIL import Image

BASE = "https://avro.academy"
H = {"Authorization": "users API-Key " + os.environ["AVRO_ACADEMY_API_KEY"]}
c = httpx.Client(base_url=BASE, headers=H, timeout=120)
STATE = "build/state.json"
state = json.load(open(STATE)) if os.path.exists(STATE) else {}
COLAB = "https://colab.research.google.com/github/avro-academy/course-materials/blob/main/data-science/starter/notebooks/module-{n}.ipynb"
TITLE = "Data Science for Beginners: Ask Better Questions, Find Answers in Data"


def save():
    json.dump(state, open(STATE, "w"), indent=1)


def check(r):
    if r.status_code >= 300:
        print(r.status_code, r.text[:1500]); sys.exit(1)
    return r.json()


outputs = json.load(open("build/outputs.json"))
lesson_src = {f[:-5]: open(f"src/lessons/{f}").read() for f in os.listdir("src/lessons")}
refs = {}  # cell key -> alt text, for cells whose chart is shown
for src in lesson_src.values():
    for key, alt in re.findall(r"\{\{cell:([\w.]+)\|([^}]+)\}\}", src):
        refs[key] = alt

# 1. cover
if "cover" not in state:
    with open("build/data-science-cover.jpg", "rb") as f:
        d = check(c.post("/api/media", files={"file": ("data-science-cover.jpg", f, "image/jpeg")},
                         data={"_payload": json.dumps({"alt": "Data Science for Beginners course cover"})}))
    state["cover"] = d["doc"]["id"]; save()
print("cover", state["cover"])

# 2. chart images (1200 px wide)
state.setdefault("charts", {})
for key, alt in refs.items():
    if key in state["charts"]:
        continue
    im = Image.open(io.BytesIO(__import__("base64").b64decode(outputs[key]["images"][0]))).convert("RGB")
    if im.width > 1200:
        im = im.resize((1200, round(im.height * 1200 / im.width)), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, "PNG", optimize=True)
    name = f"ds-{key.replace('.', '-')}.png"
    d = check(c.post("/api/media", files={"file": (name, buf.getvalue(), "image/png")},
                     data={"_payload": json.dumps({"alt": alt})}))
    state["charts"][key] = {"id": d["doc"]["id"], "filename": d["doc"]["filename"]}; save()
print("charts", len(state["charts"]))

# 3. course (draft)
if "course" not in state:
    body = {
        "title": TITLE,
        "slug": "data-science-for-beginners",
        "status": "draft",
        "featured": False,
        "summary": "Learn how data science works from question to decision: statistics, SQL, pandas, cleaning, honest charts and telling the story, with free tools in your browser.",
        "description": open("src/description.html").read(),
        "coverImage": state["cover"],
        "category": 4,
        "level": "beginner",
        "instructorName": "Avro Academy Team",
        "delivery": "self-paced",
        "access": "open",
        "sequential": False,
        "certificateEnabled": True,
        "meta": {"title": "Data Science for Beginners: Free Course",
                 "description": "Free beginner data science course: statistics, SQL, pandas, data cleaning, charts and the data science lifecycle in Google Colab. Certificate included."},
    }
    d = check(c.post("/api/courses", json=body))
    state["course"] = d["doc"]["id"]; save()
course = state["course"]
print("course", course)

# 4. downloads
files = {"zip": ("build/Data-Science-Starter-Files.zip", "application/zip", "Data Science starter files (ZIP)"),
         "pdf": ("build/Data-Science-Cheat-Sheet.pdf", "application/pdf", "Data Science cheat sheet (PDF)")}
for key, (path, mime, title) in files.items():
    if key not in state:
        with open(path, "rb") as f:
            d = check(c.post("/api/course-files", files={"file": (os.path.basename(path), f, mime)},
                             data={"_payload": json.dumps({"title": title, "course": course})}))
        state[key] = {"id": d["doc"]["id"], "filename": d["doc"]["filename"],
                      "sha256": hashlib.sha256(open(path, "rb").read()).hexdigest()}; save()
    print(key, state[key])


# 5. lesson bodies
def esc(s):
    return html.escape(s, quote=False)


def cell(m):
    key, alt = m.group(1), m.group(2)
    o = outputs[key]
    out = [f"<pre><code>{esc(o['source'])}</code></pre>"]
    if o["error"]:
        out.append("<p><strong>Result:</strong> an error.</p>")
        out.append(f"<pre><code>{esc(o['error'])}</code></pre>")
    shown = [(k, p) for k, p in o["parts"] if p.strip()]
    if shown or (alt and o["images"]):
        out.append("<p><strong>Result:</strong></p>")
    for kind, p in shown:
        out.append(p if kind == "table" else f"<pre><code>{esc(p.rstrip())}</code></pre>")
    if alt and o["images"]:
        out.append(f'<p><img src="/api/media/file/{state["charts"][key]["filename"]}" alt="{html.escape(alt)}"></p>')
    return "\n".join(out)


def render(src):
    src = re.sub(r"\{\{colab:(\d)\}\}", lambda m: COLAB.format(n=m.group(1)), src)
    src = re.sub(r"\{\{cell:([\w.]+)(?:\|([^}]+))?\}\}", cell, src)
    assert "{{" not in src, src[src.index("{{"):][:80]
    return src


os.makedirs("build/lessons", exist_ok=True)
for key, src in lesson_src.items():
    open(f"build/lessons/{key}.html", "w").write(render(src))

# 6. lessons + quizzes
m = json.load(open("src/manifest.json"))
state.setdefault("lessons", {})


def quiz(n):
    rng = random.Random(f"ds-quiz-{n}")
    qs = []
    for q in json.load(open(f"src/quizzes/q{n}.json")):
        opts = [{"text": t, "correct": bool(ok)} for t, ok in q["o"]]
        rng.shuffle(opts)
        qs.append({"question": q["q"], "multiple": bool(q.get("multi")), "explanation": q["exp"], "options": opts})
    return {"passMark": 70, "maxAttempts": 0, "showAnswers": True, "questions": qs}


ATTACH = {"1-3": ["zip", "pdf"], "8-3": ["zip"], "8-4": ["pdf"]}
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
    body = {"title": "Final quiz" if n == 8 else f"Module {n} quiz", "course": course, "type": "quiz", "durationMinutes": 5,
            "freePreview": False,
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

# 7. curriculum (course stays draft)
d = check(c.patch(f"/api/courses/{course}", json={"curriculum": curriculum, "status": "draft"}))
print("curriculum set; status:", d["doc"]["status"], "sections:", len(d["doc"]["curriculum"]))
