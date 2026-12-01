# Data Science for Beginners (course 42)

Adapted from Microsoft's Data Science for Beginners (MIT licence, checked at commit 4d2ac42; notice in `starter/LICENSE-data-science-for-beginners.txt`). The Harbour City Bike Share data is made up.

- `starter/` is what learners use. The lesson links open `starter/notebooks/module-N.ipynb` in Colab straight from this repo's **main** branch, and the notebooks load `starter/data/` from main too, so this folder must stay on main at these paths. Zipped as `build/Data-Science-Starter-Files.zip` (course file 126): `cd starter && bash ../../_tools/pack.sh ../build/Data-Science-Starter-Files.zip data-science-starter README.md LICENSE-data-science-for-beginners.txt data notebooks`.
- `cheat.html` → `build/Data-Science-Cheat-Sheet.pdf` (course file 127): `python3 _tools/build_cheatsheet.py data-science/cheat.html data-science/build/Data-Science-Cheat-Sheet.pdf "Data Science Cheat Sheet" "Data Science for Beginners"`
- Cover: `covers/course-42.jpg` (media 195). Lesson charts are media uploaded by `upload.py` (ids in `build/state.json`).

## Rebuilding

Run from `data-science/` with Python 3.11+ and `pip install pandas==2.2.3 matplotlib numpy nbformat nbclient ipykernel requests httpx pillow`:

1. `python src/make_data.py starter/data` makes the data (fixed seed, same files every time).
2. `python src/build_notebooks.py` writes the starter and answer notebooks from `src/cells.py`, runs the answers against a local copy of the data, makes `starter/data/trips_clean.csv` and saves every cell's output and chart to `build/` (ignored by git).
3. `AVRO_ACADEMY_API_KEY=... python src/upload.py` creates the course as a draft and fills it; with `--update` it rewrites existing lessons and quizzes. Lesson sources in `src/lessons/` use `{{cell:KEY|alt text}}` for a notebook cell's code and real output and `{{colab:N}}` for the notebook link. Quiz options are shuffled with a fixed seed.
