"""Notebook cells for Data Science for Beginners, one list per module.

Each entry is one of:
  ("md", text)            a markdown cell
  ("code", key, source)   a code cell; its run output is shown in the lesson with {{cell:key}}
  ("try", text)           a "Try it" markdown cell, followed by an empty code cell in the starter notebook
  ("sol", key, source)    a solution, only in the answers notebook
build_notebooks.py turns these into notebooks/module-N.ipynb and answers/module-N-answers.ipynb.
"""

DATA_URL = "https://raw.githubusercontent.com/avro-academy/course-materials/main/data-science/starter/data/"

SETUP = f'''import pandas as pd
import matplotlib.pyplot as plt

# The Harbour City Bike Share data. Using the zip instead? Upload the data folder and use DATA = "data/"
DATA = "{DATA_URL}"'''

LOAD_TRIPS = '''trips = pd.read_csv(DATA + "trips.csv")
stations = pd.read_csv(DATA + "stations.csv")
weather = pd.read_csv(DATA + "weather.csv")'''

LOAD_CLEAN = '''trips = pd.read_csv(DATA + "trips_clean.csv", parse_dates=["start_time", "end_time"])
stations = pd.read_csv(DATA + "stations.csv")
weather = pd.read_csv(DATA + "weather.csv", parse_dates=["date"])
trips = trips.merge(stations[["station_id", "name", "suburb"]], left_on="start_station", right_on="station_id")'''

MODULES = {}

# ------------------------------------------------------------------ Module 1
MODULES[1] = ("Module 1: Meet the data", [
    ("md", "Run each grey code cell with **Shift + Enter**. Run them in order, top to bottom."),
    ("code", "1.3a", SETUP + '''

trips = pd.read_csv(DATA + "trips.csv")
trips.head()'''),
    ("md", "How big is it? `shape` gives (rows, columns)."),
    ("code", "1.3b", "trips.shape"),
    ("md", "What's in each column, and what kind of data is it?"),
    ("code", "1.3c", "trips.dtypes"),
    ("code", "1.3d", '''stations = pd.read_csv(DATA + "stations.csv")
stations.head()'''),
    ("try", "**Try it:** load `weather.csv` into a variable called `weather`, then show its first 5 rows and its shape."),
    ("sol", "1.3s1", '''weather = pd.read_csv(DATA + "weather.csv")
print(weather.shape)
weather.head()'''),
    ("try", "**Try it:** how many stations are in each suburb? Use `stations[\"suburb\"].value_counts()`."),
    ("sol", "1.3s2", 'stations["suburb"].value_counts()'),
])

# ------------------------------------------------------------------ Module 2
MODULES[2] = ("Module 2: Using data fairly", [
    ("code", "2.2a", SETUP + "\n\n" + LOAD_TRIPS + '''

# Trips per member: the five who ride most
trips["member_id"].value_counts().head()'''),
    ("md", "Now look at just one member's trips."),
    ("code", "2.2b", '''one = trips[trips["member_id"] == "M1297"]
print(one["start_station"].value_counts().head(3))
print()
print(one["start_time"].str[11:13].value_counts().head(3))'''),
    ("md", "`str[11:13]` takes characters 11 and 12 of the start time: the hour."),
    ("code", "2.2c", '''stations[stations["station_id"].isin(["HC08", "HC14"])]'''),
    ("md", "A copy that's safer to share: no member IDs, and times rounded to the day."),
    ("code", "2.2d", '''shareable = trips.drop(columns=["member_id", "end_time"])
shareable["start_time"] = shareable["start_time"].str[:10]
shareable.head(3)'''),
    ("try", "**Try it:** how many members took more than 50 trips in the year? Hint: `(trips[\"member_id\"].value_counts() > 50).sum()`"),
    ("sol", "2.2s1", 'print((trips["member_id"].value_counts() > 50).sum())'),
])

# ------------------------------------------------------------------ Module 3
MODULES[3] = ("Module 3: Statistics you'll actually use", [
    ("code", "3.1a", SETUP + "\n\n" + LOAD_TRIPS + '''

print("Mean:", trips["duration_min"].mean())
print("Median:", trips["duration_min"].median())'''),
    ("code", "3.1b", 'trips["duration_min"].describe()'),
    ("code", "3.1c", 'trips.sort_values("duration_min", ascending=False)[["trip_id", "start_time", "end_time", "duration_min"]].head()'),
    ("code", "3.1d", '''ok = trips[(trips["duration_min"] > 0) & (trips["duration_min"] < 240)]
print("Mean:", round(ok["duration_min"].mean(), 1))
print("Median:", ok["duration_min"].median())'''),
    ("code", "3.1e", 'ok.groupby("rider_type")["duration_min"].median()'),
    ("try", "**Try it:** find the mean, median and standard deviation of `distance_km`. Which is bigger, the mean or the median? What does that tell you?"),
    ("sol", "3.1s1", 'trips["distance_km"].agg(["mean", "median", "std"]).round(2)'),
    # 3.2 probability and distributions
    ("code", "3.2a", '''electric = (trips["bike_type"] == "electric").mean()
wet = (weather["rain_mm"] > 0).mean()
print("Chance a trip is on an e-bike:", round(electric, 2))
print("Chance a day is wet:", round(wet, 2))'''),
    ("code", "3.2b", '''weather["max_temp_c"].plot.hist(bins=20, edgecolor="white")
plt.xlabel("Top temperature (°C)")
plt.ylabel("Number of days")
plt.show()'''),
    ("code", "3.2c", '''weather["rain_mm"].plot.hist(bins=20, edgecolor="white")
plt.xlabel("Rain (mm)")
plt.ylabel("Number of days")
plt.show()'''),
    ("code", "3.2d", '''two_wet = wet * wet
print("Chance two days in a row are wet, if days were independent:", round(two_wet, 2))'''),
    ("try", "**Try it:** what's the chance a day is hotter than 25°C? And the chance a day is both hotter than 25°C and wet?"),
    ("sol", "3.2s1", '''hot = weather["max_temp_c"] > 25
print(round(hot.mean(), 2))
print(round((hot & (weather["rain_mm"] > 0)).mean(), 2))'''),
    # 3.3 correlation
    ("code", "3.3a", '''trips["day"] = pd.to_datetime(trips["start_time"], format="mixed", dayfirst=True).dt.normalize()
daily = trips.groupby("day").size().rename("trips")

weather["date"] = pd.to_datetime(weather["date"])
days = weather.set_index("date").join(daily).fillna(0)
days.head()'''),
    ("code", "3.3b", 'days.corr().round(2)'),
    ("code", "3.3c", '''days.plot.scatter(x="rain_mm", y="trips", alpha=0.5)
plt.xlabel("Rain (mm)")
plt.ylabel("Trips that day")
plt.show()'''),
    ("code", "3.3d", 'days.groupby(days["rain_mm"] > 0)["trips"].mean().round(1)'),
    ("try", "**Try it:** make a scatter plot of `max_temp_c` against `trips`. Does the pattern match the correlation of 0.57?"),
    ("sol", "3.3s1", '''days.plot.scatter(x="max_temp_c", y="trips", alpha=0.5)
plt.show()'''),
])

# ------------------------------------------------------------------ Module 4
MODULES[4] = ("Module 4: Where data lives", [
    ("code", "4.1a", SETUP + "\n\n" + LOAD_TRIPS + '''
import sqlite3

con = sqlite3.connect(":memory:")          # a database that lives in memory
trips.to_sql("trips", con, index=False)
stations.to_sql("stations", con, index=False)
print("Tables ready")'''),
    ("code", "4.1b", '''pd.read_sql("""
    SELECT start_station, COUNT(*) AS trips
    FROM trips
    GROUP BY start_station
    ORDER BY trips DESC
    LIMIT 5
""", con)'''),
    ("code", "4.1c", '''pd.read_sql("""
    SELECT s.name, s.suburb, COUNT(*) AS trips
    FROM trips t
    JOIN stations s ON t.start_station = s.station_id
    GROUP BY s.name, s.suburb
    ORDER BY trips DESC
    LIMIT 5
""", con)'''),
    ("try", "**Try it:** change the query to count trips per **suburb** instead of per station."),
    ("sol", "4.1s1", '''pd.read_sql("""
    SELECT s.suburb, COUNT(*) AS trips
    FROM trips t
    JOIN stations s ON t.start_station = s.station_id
    GROUP BY s.suburb
    ORDER BY trips DESC
""", con)'''),
    # 4.2 JSON
    ("code", "4.2a", '''import json
import requests

# Using the zip instead? feedback = json.load(open("data/feedback.json"))
feedback = requests.get(DATA + "feedback.json").json()
print(len(feedback), "comments")
print(json.dumps(feedback[31], indent=2))'''),
    ("code", "4.2b", 'print(json.dumps(feedback[13], indent=2))'),
    ("code", "4.2c", '''print("Have a station:", sum("station" in doc for doc in feedback))
print("Have a reply:", sum("reply" in doc for doc in feedback))
print("Ask for a new site:", sum("requested_site" in doc for doc in feedback))'''),
    ("code", "4.2d", '''fb = pd.json_normalize(feedback)
print(fb.columns.tolist())
fb[["id", "station", "rating", "rider.type", "requested_site"]].head()'''),
    ("code", "4.2e", 'fb["requested_site"].value_counts()'),
    ("try", "**Try it:** which stations get the most \"dock full\" complaints? Hint: `fb.explode(\"tags\")` gives one row per tag."),
    ("sol", "4.2s1", '''tags = fb.explode("tags")
tags[tags["tags"] == "dock full"]["station"].value_counts()'''),
])

# ------------------------------------------------------------------ Module 5
MODULES[5] = ("Module 5: Getting data ready", [
    ("code", "5.1a", SETUP + "\n\n" + LOAD_TRIPS + '''

trips[["start_station", "rider_type", "distance_km"]].head(3)'''),
    ("code", "5.1b", '''electric = trips[trips["bike_type"] == "electric"]
print(len(electric), "e-bike trips")

long_casual = trips[(trips["distance_km"] > 8) & (trips["rider_type"] == "casual")]
print(len(long_casual), "casual trips over 8 km")'''),
    ("code", "5.1c", 'trips.sort_values("distance_km", ascending=False)[["trip_id", "start_station", "end_station", "distance_km"]].head(3)'),
    ("code", "5.1d", '''trips["speed_kmh"] = trips["distance_km"] / (trips["duration_min"] / 60)
trips.groupby("bike_type")["speed_kmh"].median().round(1)'''),
    ("code", "5.1e", '''trips.groupby("start_station").agg(
    trips=("trip_id", "count"),
    avg_km=("distance_km", "mean"),
).sort_values("trips", ascending=False).head().round(1)'''),
    ("try", "**Try it:** find the median trip distance for each `rider_type`."),
    ("sol", "5.1s1", 'trips.groupby("rider_type")["distance_km"].median()'),
    # 5.2 cleaning
    ("code", "5.2a", '''trips = pd.read_csv(DATA + "trips.csv")    # start again from the raw file
print("Rows:", len(trips))
print("Exact duplicates:", trips.duplicated().sum())
trips = trips.drop_duplicates()
print("Rows now:", len(trips))'''),
    ("code", "5.2b", 'trips.isna().sum()'),
    ("code", "5.2c", 'trips["rider_type"].value_counts(dropna=False)'),
    ("code", "5.2d", '''trips["rider_type"] = trips["rider_type"].str.lower().fillna("unknown")
trips["rider_type"].value_counts()'''),
    ("code", "5.2e", 'pd.to_datetime(trips["start_time"])'),
    ("code", "5.2f", '''trips["start_time"] = pd.to_datetime(trips["start_time"], format="mixed", dayfirst=True)
trips["end_time"] = pd.to_datetime(trips["end_time"], format="mixed", dayfirst=True)
trips[["start_time", "end_time"]].dtypes'''),
    ("code", "5.2g", '''trips["duration_min"] = (trips["end_time"] - trips["start_time"]).dt.total_seconds() / 60

not_returned = trips["end_time"].isna()
impossible = (trips["duration_min"] <= 0) | (trips["duration_min"] > 240)
print("Not returned:", not_returned.sum())
print("Impossible times:", impossible.sum())'''),
    ("code", "5.2h", '''clean = trips[~not_returned & ~impossible].copy()
print(len(clean), "clean trips")
clean.to_csv("trips_clean.csv", index=False)'''),
    ("try", "**Try it:** check `clean[\"duration_min\"].describe()`. Are the minimum and maximum believable now?"),
    ("sol", "5.2s1", 'clean["duration_min"].describe().round(1)'),
])

# ------------------------------------------------------------------ Module 6
MODULES[6] = ("Module 6: Charts that answer questions", [
    ("md", "From here on we use `trips_clean.csv`: the cleaned trips from Module 5, with the station name and suburb added."),
    ("code", "6.1a", SETUP + "\n\n" + LOAD_CLEAN + '''

by_suburb = trips["suburb"].value_counts().sort_values()
by_suburb.plot.barh()
plt.title("The University and Old Town start the most trips")
plt.xlabel("Trips started in 2025")
plt.ylabel("")
plt.show()'''),
    ("code", "6.1b", '''monthly = trips.groupby([trips["start_time"].dt.month, "rider_type"]).size().unstack()
monthly = monthly[["member", "casual"]]
monthly.plot(marker="o")
plt.title("Members and casual riders both ride about half as much in winter")
plt.xlabel("Month")
plt.ylabel("Trips")
plt.xticks(range(1, 13))
plt.show()'''),
    ("try", "**Try it:** make a bar chart of trips by day of the week. Hint: `trips[\"start_time\"].dt.day_name()`. Can you put the days in order, Monday first?"),
    ("sol", "6.1s1", '''order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
trips["start_time"].dt.day_name().value_counts().reindex(order).plot.bar()
plt.ylabel("Trips")
plt.show()'''),
    # 6.2 distributions
    ("code", "6.2a", '''trips["duration_min"].plot.hist(bins=40, edgecolor="white")
plt.title("Most trips take 10 to 30 minutes")
plt.xlabel("Trip length (minutes)")
plt.ylabel("Number of trips")
plt.show()'''),
    ("code", "6.2b", '''members = trips[trips["rider_type"] == "member"]["duration_min"]
casuals = trips[trips["rider_type"] == "casual"]["duration_min"]
plt.boxplot([members, casuals])
plt.xticks([1, 2], ["Member", "Casual"])
plt.title("Casual riders take longer, and vary more")
plt.ylabel("Trip length (minutes)")
plt.show()'''),
    ("try", "**Try it:** draw two histograms of `distance_km` on one chart, one for classic and one for electric bikes. Use `alpha=0.5` so you can see both, and add `plt.legend()`."),
    ("sol", "6.2s1", '''for bike in ["classic", "electric"]:
    trips[trips["bike_type"] == bike]["distance_km"].plot.hist(bins=30, alpha=0.5, label=bike)
plt.xlabel("Distance (km)")
plt.legend()
plt.show()'''),
    # 6.3 proportions
    ("code", "6.3a", '''trips["bike_type"].value_counts().plot.pie(autopct="%1.0f%%")
plt.title("About a third of trips are on e-bikes")
plt.ylabel("")
plt.show()'''),
    ("code", "6.3b", '''trips["name"].value_counts().plot.pie()
plt.title("Trips by start station (hard to read!)")
plt.ylabel("")
plt.show()'''),
    ("code", "6.3c", '''trips["weekend"] = trips["start_time"].dt.dayofweek >= 5
share = pd.crosstab(trips["weekend"], trips["rider_type"], normalize="index") * 100
share.index = ["Weekday", "Weekend"]
share[["member", "casual", "unknown"]].plot.barh(stacked=True)
plt.title("Weekends belong to casual riders")
plt.xlabel("Share of trips (%)")
plt.legend(loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=3)
plt.show()'''),
    ("try", "**Try it:** make a stacked bar showing the share of classic and electric bikes for each suburb. Hint: `pd.crosstab(trips[\"suburb\"], trips[\"bike_type\"], normalize=\"index\")`."),
    ("sol", "6.3s1", '''(pd.crosstab(trips["suburb"], trips["bike_type"], normalize="index") * 100).plot.barh(stacked=True)
plt.xlabel("Share of trips (%)")
plt.show()'''),
    # 6.4 relationships
    ("code", "6.4a", '''daily = trips.groupby(trips["start_time"].dt.normalize()).size().rename("trips")
days = weather.set_index("date").join(daily).fillna(0)
wet = days["rain_mm"] > 0
plt.scatter(days[~wet]["max_temp_c"], days[~wet]["trips"], alpha=0.6, label="Dry day")
plt.scatter(days[wet]["max_temp_c"], days[wet]["trips"], alpha=0.6, label="Wet day")
plt.title("Warm, dry days are the busiest")
plt.xlabel("Top temperature (°C)")
plt.ylabel("Trips that day")
plt.legend()
plt.show()'''),
    ("code", "6.4b", '''days["trips"].plot(alpha=0.3, label="Each day")
days["trips"].rolling(7).mean().plot(label="7-day average")
plt.title("Riding follows the seasons")
plt.ylabel("Trips")
plt.xlabel("")
plt.legend()
plt.show()'''),
    ("try", "**Try it:** make a scatter plot of `distance_km` against `duration_min` for all trips. Do longer trips always take longer? Why are some short trips so slow?"),
    ("sol", "6.4s1", '''trips.plot.scatter(x="distance_km", y="duration_min", alpha=0.2)
plt.show()'''),
    # 6.5 honest charts
    ("code", "6.5a", '''trips["day"] = trips["start_time"].dt.normalize()
per_day = trips.groupby(["day", "weekend"]).size().groupby("weekend").mean()
per_day.index = ["Weekday", "Weekend"]

fig, (left, right) = plt.subplots(1, 2, figsize=(9, 3.5))
per_day.plot.bar(ax=left, rot=0)
left.set_ylim(14, 17.5)
left.set_title("Misleading: axis starts at 14")
per_day.plot.bar(ax=right, rot=0)
right.set_title("Honest: axis starts at 0")
plt.tight_layout()
plt.show()
print(per_day.round(1))'''),
    ("code", "6.5b", '''counts = trips["suburb"].value_counts().sort_values()
colours = ["tab:orange" if s == "Southgate" else "lightgrey" for s in counts.index]
counts.plot.barh(color=colours)
plt.title("Southgate starts the fewest trips of any suburb")
plt.xlabel("Trips started in 2025")
plt.ylabel("")
for i, value in enumerate(counts):
    plt.text(value + 10, i, str(value), va="center")
plt.xlim(0, counts.max() * 1.12)
plt.show()'''),
    ("try", "**Try it:** take any chart you made in this module and give it a title that says what it shows, axis labels with units, and one highlighted bar or line."),
])

# ------------------------------------------------------------------ Module 7
MODULES[7] = ("Module 7: The data science lifecycle", [
    ("code", "7.2a", SETUP + "\n\n" + LOAD_CLEAN + '''

trips["hour"] = trips["start_time"].dt.hour
trips["weekend"] = trips["start_time"].dt.dayofweek >= 5
hours = trips.groupby(["hour", "weekend"]).size().unstack()
hours.columns = ["Weekday", "Weekend"]
hours.plot(marker="o")
plt.title("Weekdays have two rush hours; weekends peak after lunch")
plt.xlabel("Hour the trip started")
plt.xticks(range(5, 24, 2))
plt.ylabel("Trips")
plt.show()'''),
    ("code", "7.2b", '''leaving = trips["start_station"].value_counts()
arriving = trips["end_station"].value_counts()
flow = pd.DataFrame({"leaving": leaving, "arriving": arriving})
flow["net"] = flow["arriving"] - flow["leaving"]
flow = flow.join(stations.set_index("station_id")[["name", "docks"]])
flow.sort_values("net", ascending=False).head()'''),
    ("code", "7.2c", '''import requests
fb = pd.json_normalize(requests.get(DATA + "feedback.json").json())
full = fb[fb["tags"].apply(lambda tags: "dock full" in tags)]
full["station"].value_counts().head()'''),
    ("code", "7.2d", '''sites = pd.read_csv(DATA + "candidate_sites.csv")
sites["requests"] = sites["site"].map(fb["requested_site"].value_counts()).fillna(0).astype(int)
sites[["site", "residents_within_500m", "jobs_within_500m", "nearest_station_km", "requests", "install_cost_aud"]]'''),
    ("code", "7.2e", '''score = sites.copy()
for col in ["residents_within_500m", "jobs_within_500m", "requests", "nearest_station_km"]:
    score[col + "_rank"] = score[col].rank(ascending=False)
score["points"] = score[[c for c in score.columns if c.endswith("_rank")]].sum(axis=1)
score.sort_values("points")[["site", "points", "install_cost_aud"]]'''),
    ("md", "Lower points = better (a rank of 1 is the best on that measure). Is this a fair way to score? Read lesson 7.2 before you trust it."),
    ("try", "**Try it:** change the score so jobs count twice as much as residents. Does the top three change?"),
    ("sol", "7.2s1", '''score["points2"] = (score["residents_within_500m_rank"] + 2 * score["jobs_within_500m_rank"]
                   + score["requests_rank"] + score["nearest_station_km_rank"])
score.sort_values("points2")[["site", "points2"]].head(3)'''),
    ("try", "**Try it:** find the net flow for weekday mornings only (start hour 6 to 9). Which stations fill up as people arrive for work and study?"),
    ("sol", "7.2s2", '''mornings = trips[(trips["hour"].between(6, 9)) & (~trips["weekend"])]
morning_flow = mornings["end_station"].value_counts() - mornings["start_station"].value_counts()
morning_flow.sort_values(ascending=False).head()'''),
    # 7.3 communicate
    ("code", "7.3a", '''top = score.sort_values("points").reset_index(drop=True)
colours = ["tab:orange" if i < 3 else "lightgrey" for i in range(len(top))]
plt.barh(top["site"], top["requests"], color=colours)
plt.gca().invert_yaxis()
plt.title("Our top three sites are also the three riders ask for most")
plt.xlabel("Rider requests in 2025 feedback")
plt.show()'''),
    ("try", "**Try it:** write three sentences for the council: what you recommend, the strongest evidence, and one thing you're unsure about."),
])

# ------------------------------------------------------------------ Module 8
MODULES[8] = ("Module 8: Practice project", [
    ("md", "Your Harbour City report. Use the cells below for the charts and numbers that back up your recommendation. The steps are in lesson 8.3."),
    ("code", "8.3a", SETUP + "\n\n" + LOAD_CLEAN + '''
import requests
fb = pd.json_normalize(requests.get(DATA + "feedback.json").json())
sites = pd.read_csv(DATA + "candidate_sites.csv")
print(len(trips), "trips,", len(fb), "comments,", len(sites), "candidate sites")'''),
    ("try", "**Step 1:** is the scheme growing or shrinking? Compare trips per month, and check the weather in those months before you decide."),
    ("sol", "8.3s1", '''monthly = trips.groupby(trips["start_time"].dt.month).size()
month_weather = weather.groupby(weather["date"].dt.month).agg(rain_days=("rain_mm", lambda r: (r > 0).sum()),
                                                            avg_top=("max_temp_c", "mean"))
month_weather.assign(trips=monthly).round(1)'''),
    ("try", "**Step 2:** which stations are under the most pressure? Use net flow (Module 7) and the \"dock full\" comments."),
    ("sol", "8.3s2", '''flow = pd.DataFrame({"leaving": trips["start_station"].value_counts(),
                     "arriving": trips["end_station"].value_counts()})
flow["net"] = flow["arriving"] - flow["leaving"]
full = fb[fb["tags"].apply(lambda t: "dock full" in t)]["station"].value_counts()
flow.join(stations.set_index("station_id")[["name", "docks"]]).assign(full_complaints=full).fillna(0).sort_values("net", ascending=False).head()'''),
    ("try", "**Step 3:** pick three sites from `candidate_sites.csv`. Score them your own way and say why your weights are fair."),
    ("sol", "8.3s3", '''sites["requests"] = sites["site"].map(fb["requested_site"].value_counts()).fillna(0)
sites["people"] = sites["residents_within_500m"] + sites["jobs_within_500m"]
sites["cost_per_person"] = (sites["install_cost_aud"] / sites["people"]).round(1)
sites.sort_values("cost_per_person")[["site", "people", "requests", "nearest_station_km", "cost_per_person"]]'''),
    ("try", "**Step 4:** make your one best chart: a title that says the finding, labels with units, the important bars highlighted."),
])
