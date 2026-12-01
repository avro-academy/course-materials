"""Build the starter and answer notebooks, run the answers, and save every cell's output.

    python build_notebooks.py            (run from data-science/)

Writes starter/notebooks/module-N.ipynb (no outputs, empty Try it cells),
starter/notebooks/answers/module-N-answers.ipynb (with outputs), src/outputs.json
(text, HTML tables and chart PNGs per cell key, used by build_lessons.py) and
starter/data/trips_clean.csv (made by running Module 5's cleaning).
"""
import base64, http.server, json, os, re, shutil, socketserver, sys, threading
import nbformat
from nbclient import NotebookClient

sys.path.insert(0, "src")
from cells import MODULES, DATA_URL

ROOT = os.getcwd()
DATA_DIR = os.path.join(ROOT, "starter", "data")
NB_DIR = os.path.join(ROOT, "starter", "notebooks")
ANS_DIR = os.path.join(NB_DIR, "answers")
os.makedirs(ANS_DIR, exist_ok=True)
COLAB = "https://colab.research.google.com/github/avro-academy/course-materials/blob/main/data-science/starter/notebooks/"


def notebook(n, answers):
    title, cells = MODULES[n]
    nb = nbformat.v4.new_notebook()
    nb.metadata = {"kernelspec": {"name": "python3", "display_name": "Python 3"}, "language_info": {"name": "python"},
                   "colab": {"provenance": []}}
    head = (f"# Data Science for Beginners · {title}\n\nAvro Academy · Harbour City Bike Share (made-up data)"
            + ("\n\n**Answers notebook.** Try each task yourself first." if answers else ""))
    nb.cells.append(nbformat.v4.new_markdown_cell(head))
    for c in cells:
        kind = c[0]
        if kind == "md":
            nb.cells.append(nbformat.v4.new_markdown_cell(c[1]))
        elif kind == "code":
            cell = nbformat.v4.new_code_cell(c[2]); cell.metadata["key"] = c[1]; nb.cells.append(cell)
        elif kind == "try":
            nb.cells.append(nbformat.v4.new_markdown_cell(c[1]))
            if not answers:
                nb.cells.append(nbformat.v4.new_code_cell("# Your code here\n"))
        elif kind == "sol" and answers:
            cell = nbformat.v4.new_code_cell(c[2]); cell.metadata["key"] = c[1]; nb.cells.append(cell)
    for i, cell in enumerate(nb.cells):
        cell["id"] = f"c{n}-{i:02d}"
    return nb


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve():
    handler = lambda *a, **k: Quiet(*a, directory=DATA_DIR, **k)
    srv = socketserver.TCPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{srv.server_address[1]}/"


def clean_table(html):
    m = re.search(r"<table.*?</table>", html, re.S)
    if not m:
        return None
    t = m.group(0)
    t = re.sub(r"<(\w+)[^>]*>", r"<\1>", t)
    t = re.sub(r"\s*\n\s*", "", t)
    return t


def run(nb, local_url, workdir):
    run_nb = nbformat.from_dict(json.loads(json.dumps(nb)))
    for cell in run_nb.cells:
        if cell.cell_type == "code":
            cell.source = cell.source.replace(DATA_URL, local_url)
    hidden = nbformat.v4.new_code_cell("%config InlineBackend.figure_format = 'retina'\nimport warnings; warnings.filterwarnings('ignore')")
    hidden["id"] = "hidden"
    run_nb.cells.insert(0, hidden)
    NotebookClient(run_nb, timeout=300, kernel_name="python3", allow_errors=True,
                   resources={"metadata": {"path": workdir}}).execute()
    run_nb.cells.pop(0)
    for cell in run_nb.cells:
        if cell.cell_type == "code":
            cell.source = cell.source.replace(local_url, DATA_URL)
            cell.execution_count = None
            for o in cell.get("outputs", []):
                if "execution_count" in o:
                    o["execution_count"] = None
    return run_nb


def collect(run_nb, out):
    for cell in run_nb.cells:
        key = cell.metadata.get("key")
        if not key:
            continue
        text, tables, images, error = [], [], [], None
        for o in cell.outputs:
            if o.output_type == "stream":
                text.append(o.text)
            elif o.output_type in ("execute_result", "display_data"):
                d = o.data
                if "image/png" in d:
                    images.append(d["image/png"])
                elif "text/html" in d and clean_table(d["text/html"]):
                    if text:
                        tables.append(("text", "".join(text))); text = []
                    tables.append(("table", clean_table(d["text/html"])))
                elif "text/plain" in d:
                    text.append(d["text/plain"] + "\n")
            elif o.output_type == "error":
                error = f"{o.ename}: {o.evalue}"
        parts = tables + ([("text", "".join(text))] if text else [])
        out[key] = {"source": cell.source, "parts": parts, "images": images, "error": error}


def shrink(nb, width=800):
    """Smaller chart images in the answers notebooks, to keep the zip small."""
    import io
    from PIL import Image
    for cell in nb.cells:
        for o in cell.get("outputs", []):
            d = o.get("data", {})
            if "image/png" in d:
                im = Image.open(io.BytesIO(base64.b64decode(d["image/png"])))
                if im.width > width:
                    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
                buf = io.BytesIO(); im.convert("P", palette=Image.ADAPTIVE, colors=128).save(buf, "PNG", optimize=True)
                d["image/png"] = base64.b64encode(buf.getvalue()).decode()
                o.get("metadata", {}).pop("image/png", None)


def main():
    url = serve()
    outputs = {}
    work = os.path.join(ROOT, "build", "run")
    shutil.rmtree(work, ignore_errors=True); os.makedirs(work)
    order = [1, 2, 3, 4, 5, 6, 7, 8]
    for n in order:
        starter = notebook(n, answers=False)
        nbformat.write(starter, os.path.join(NB_DIR, f"module-{n}.ipynb"))
        ans = run(notebook(n, answers=True), url, work)
        collect(ans, outputs)
        shrink(ans)
        nbformat.write(ans, os.path.join(ANS_DIR, f"module-{n}-answers.ipynb"))
        errs = [k for k, v in outputs.items() if v["error"] and k.startswith(f"{n}.")]
        print(f"module {n}: ran, errors in {errs or 'none'}")
        if n == 5:
            shutil.copy(os.path.join(work, "trips_clean.csv"), os.path.join(DATA_DIR, "trips_clean.csv"))
    json.dump(outputs, open(os.path.join(ROOT, "build", "outputs.json"), "w"))
    imgs = os.path.join(ROOT, "build", "charts")
    shutil.rmtree(imgs, ignore_errors=True); os.makedirs(imgs)
    for key, v in outputs.items():
        for i, png in enumerate(v["images"]):
            open(os.path.join(imgs, f"ds-{key.replace('.', '-')}{'-' + str(i + 1) if i else ''}.png"), "wb").write(base64.b64decode(png))
    print(len(outputs), "cells,", len(os.listdir(imgs)), "charts")


main()
