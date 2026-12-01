# Data Science for Beginners: starter files

Starter files for the free Avro Academy course **Data Science for Beginners: Ask Better Questions, Find Answers in Data** (avro.academy).

## What's here

| Folder or file | What it is |
| --- | --- |
| `data/trips.csv` | Every Harbour City Bike Share trip in 2025, with deliberate mistakes to clean (Module 5) |
| `data/trips_clean.csv` | The same trips after the Module 5 cleaning, used from Module 6 on |
| `data/stations.csv` | The 20 stations |
| `data/weather.csv` | Each day's top temperature and rain |
| `data/feedback.json` | 300 rider comments (Module 4) |
| `data/candidate_sites.csv` | Eight possible sites for new stations (Modules 7 and 8) |
| `notebooks/module-1.ipynb` … `module-8.ipynb` | The notebook for each module, with empty "Try it" cells |
| `notebooks/answers/` | The same notebooks with answers and results |

Harbour City and all its data are made up for this course.

## Using them

The easiest way is to open each notebook from the links in the lessons: it runs in Google Colab and loads the data from the web, so you don't need this zip at all.

To work from these files instead:

1. Go to colab.research.google.com, choose **File > Upload notebook** and pick a notebook from `notebooks/`.
2. Open the **Files** panel on the left and upload the files from `data/` into a folder called `data`.
3. In the first cell, change the `DATA = "https://..."` line to `DATA = "data/"`.
4. In Modules 4, 7 and 8, load the feedback with `json.load(open("data/feedback.json"))` (Module 4) or `pd.json_normalize(json.load(open("data/feedback.json")))` (Modules 7 and 8, after `import json`) instead of `requests.get(...)`.

The notebooks also run in Jupyter on your own computer with Python 3.10 or newer, pandas and matplotlib.

Checked with Python 3.13, pandas 2.2.3 and matplotlib 3.11.

## Licence

This course is adapted from Microsoft's [Data Science for Beginners](https://github.com/microsoft/Data-Science-For-Beginners), used under the MIT licence: see `LICENSE-data-science-for-beginners.txt`. Avro Academy is not affiliated with or endorsed by Microsoft.
