"""Make the Harbour City Bike Share data (all made up) for Data Science for Beginners.

    python make_data.py OUT_DIR

Writes stations.csv, weather.csv, trips.csv, feedback.json and candidate_sites.csv.
Fixed seed, so the files are the same every run. Harbour City is a made-up place.
The trips file has deliberate problems for Module 5: duplicates, blanks, a few
impossible rides and some dates written day-first.
"""
import csv, json, math, os, random, sys
from datetime import date, datetime, timedelta

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
rng = random.Random(2025)
YEAR = 2025

# ---------------------------------------------------------------- stations
# id, name, suburb, docks, lat, lon, opened, casual weight, commuter weight
STATIONS = [
    ("HC01", "Harbour Wharf", "Harbourside", 24, -34.4012, 150.9021, "2021-03-01", 10, 3),
    ("HC02", "Ferry Terminal", "Harbourside", 20, -34.3988, 150.8984, "2021-03-01", 6, 5),
    ("HC03", "Town Hall", "Old Town", 18, -34.4061, 150.8932, "2021-03-01", 3, 7),
    ("HC04", "Market Square", "Old Town", 16, -34.4079, 150.8967, "2021-03-01", 5, 4),
    ("HC05", "Library Lane", "Old Town", 12, -34.4096, 150.8911, "2022-08-15", 2, 3),
    ("HC06", "Uni Main Gate", "University", 20, -34.4174, 150.8790, "2021-03-01", 2, 9),
    ("HC07", "Science Park", "University", 14, -34.4202, 150.8752, "2022-08-15", 1, 5),
    ("HC08", "Student Village", "University", 16, -34.4231, 150.8811, "2021-03-01", 2, 7),
    ("HC09", "Northbank Station", "Northbank", 18, -34.3921, 150.8902, "2021-03-01", 2, 9),
    ("HC10", "Riverside Park", "Northbank", 12, -34.3897, 150.8960, "2022-08-15", 5, 2),
    ("HC11", "Eastport Beach", "Eastport", 16, -34.4055, 150.9150, "2021-03-01", 8, 1),
    ("HC12", "Surf Club", "Eastport", 10, -34.4110, 150.9178, "2023-11-01", 6, 1),
    ("HC13", "Hillcrest Shops", "Hillcrest", 10, -34.4249, 150.8962, "2022-08-15", 1, 2),
    ("HC14", "Hillcrest Pool", "Hillcrest", 8, -34.4281, 150.9001, "2023-11-01", 2, 1),
    ("HC15", "Southgate Mall", "Southgate", 14, -34.4302, 150.8893, "2022-08-15", 3, 3),
    ("HC16", "Southgate Oval", "Southgate", 10, -34.4335, 150.8850, "2023-11-01", 2, 1),
    ("HC17", "Tech Quarter", "Old Town", 16, -34.4041, 150.8880, "2022-08-15", 1, 7),
    ("HC18", "Art Gallery", "Harbourside", 12, -34.4030, 150.9060, "2022-08-15", 5, 2),
    ("HC19", "Botanic Gardens", "Northbank", 12, -34.3940, 150.9035, "2022-08-15", 6, 1),
    ("HC20", "Bay Road", "Eastport", 10, -34.4150, 150.9110, "2023-11-01", 3, 2),
]
SID = [s[0] for s in STATIONS]
POS = {s[0]: (s[4], s[5]) for s in STATIONS}
CASUAL_W = [s[7] for s in STATIONS]
COMMUTE_W = [s[8] for s in STATIONS]
# casual riders tend to finish by the water
CASUAL_END_W = [w * (1.6 if s[2] in ("Harbourside", "Eastport") else 1) for w, s in zip(CASUAL_W, STATIONS)]

with open(os.path.join(OUT, "stations.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["station_id", "name", "suburb", "docks", "latitude", "longitude", "opened"])
    for s in STATIONS:
        w.writerow(s[:7])


def km(a, b):
    (la1, lo1), (la2, lo2) = POS[a], POS[b]
    p = math.pi / 180
    h = math.sin((la2 - la1) * p / 2) ** 2 + math.cos(la1 * p) * math.cos(la2 * p) * math.sin((lo2 - lo1) * p / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(h))


# ---------------------------------------------------------------- weather
days = [date(YEAR, 1, 1) + timedelta(d) for d in range(365)]
weather = {}
for d in days:
    doy = d.timetuple().tm_yday
    season = math.cos(2 * math.pi * (doy - 20) / 365)           # +1 mid Jan, -1 mid Jul
    temp = round(21 + 6.5 * season + rng.gauss(0, 2.6), 1)
    wet_chance = 0.27 + 0.08 * (-season)                         # a bit wetter in winter
    rain = round(rng.expovariate(1 / 7.5), 1) if rng.random() < wet_chance else 0.0
    if rain > 0:
        temp = round(temp - rng.uniform(1, 3), 1)
    weather[d] = (temp, rain)

with open(os.path.join(OUT, "weather.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["date", "max_temp_c", "rain_mm"])
    for d in days:
        w.writerow([d.isoformat(), *weather[d]])

# ---------------------------------------------------------------- members
# each member has a home and a work station; a few ride a lot
members = []
for i in range(420):
    home = rng.choices(SID, weights=[5 if s[2] in ("Northbank", "Southgate", "Hillcrest", "Eastport", "University") else 2 for s in STATIONS])[0]
    work = rng.choices(SID, weights=COMMUTE_W)[0]
    while work == home:
        work = rng.choices(SID, weights=COMMUTE_W)[0]
    members.append({"id": f"M{1001 + i}", "home": home, "work": work, "keen": rng.paretovariate(1.6)})
MEMBER_W = [m["keen"] for m in members]


def semester(d):
    return (date(YEAR, 2, 24) <= d <= date(YEAR, 6, 13)) or (date(YEAR, 7, 21) <= d <= date(YEAR, 10, 31))


# ---------------------------------------------------------------- trips
trips = []
for d in days:
    temp, rain = weather[d]
    weekend = d.weekday() >= 5
    holiday = d in (date(YEAR, 1, 1), date(YEAR, 1, 27), date(YEAR, 4, 18), date(YEAR, 4, 21), date(YEAR, 4, 25),
                    date(YEAR, 6, 9), date(YEAR, 10, 6), date(YEAR, 12, 25), date(YEAR, 12, 26))
    base = 15.5
    base *= math.exp(-0.075 * rain) * (0.75 if rain > 0 else 1)
    base *= max(0.45, 1 + 0.035 * (temp - 20))
    base *= 1.12 if (weekend or holiday) else 1
    if semester(d) and not weekend:
        base *= 1.12
    n = max(0, int(rng.gauss(base, math.sqrt(base) * 1.1) + 0.5))
    for _ in range(n):
        p_member = 0.38 if (weekend or holiday) else 0.68
        rider = "member" if rng.random() < p_member else "casual"
        mem = None
        if rider == "member":
            mem = rng.choices(members, weights=MEMBER_W)[0]
            if not (weekend or holiday) and rng.random() < 0.75:
                if rng.random() < 0.5:
                    hour = rng.gauss(8.0, 0.7); start, end = mem["home"], mem["work"]
                else:
                    hour = rng.gauss(17.3, 0.9); start, end = mem["work"], mem["home"]
            else:
                hour = rng.gauss(13, 3.2)
                start = rng.choices(SID, weights=COMMUTE_W)[0]
                end = rng.choices(SID, weights=COMMUTE_W)[0]
        else:
            hour = rng.gauss(13.8, 2.8)
            start = rng.choices(SID, weights=CASUAL_W)[0]
            end = start if rng.random() < 0.12 else rng.choices(SID, weights=CASUAL_END_W)[0]
        hour = min(max(hour, 5.5), 22.8)
        start_dt = datetime(d.year, d.month, d.day) + timedelta(minutes=int(hour * 60) + rng.randint(0, 59) - 30)
        if start_dt.date() != d:
            start_dt = datetime(d.year, d.month, d.day, 12, rng.randint(0, 59))
        bike = "electric" if rng.random() < 0.36 else "classic"
        if start == end:
            dist = round(rng.uniform(2.0, 9.0), 1)
        else:
            dist = round(km(start, end) * rng.uniform(1.25, 1.55), 1)
        speed = (17.5 if bike == "electric" else 13.0) * (0.78 if rider == "casual" else 1) * rng.uniform(0.85, 1.15)
        mins = dist / speed * 60 + rng.uniform(1, 3)
        if rider == "casual":
            mins += rng.expovariate(1 / 9)
        mins = max(2, round(mins))
        trips.append({"start": start_dt, "mins": mins, "start_station": start, "end_station": end,
                      "rider_type": rider, "member_id": mem["id"] if mem else "", "bike_type": bike, "distance_km": dist})

trips.sort(key=lambda t: t["start"])
rows = []
for i, t in enumerate(trips):
    end_dt = t["start"] + timedelta(minutes=t["mins"])
    rows.append({"trip_id": f"T{100001 + i}", "start_time": t["start"].strftime("%Y-%m-%d %H:%M"),
                 "end_time": end_dt.strftime("%Y-%m-%d %H:%M"), "start_station": t["start_station"],
                 "end_station": t["end_station"], "rider_type": t["rider_type"], "member_id": t["member_id"],
                 "bike_type": t["bike_type"], "distance_km": t["distance_km"], "duration_min": t["mins"]})

# --- the deliberate mess
idx = list(range(len(rows)))
rng.shuffle(idx)
pos = 0
def take(k):
    global pos
    out = idx[pos:pos + k]; pos += k; return out
for i in take(8):                      # bikes left undocked for hours: impossible rides
    extra = rng.randint(9 * 60, 30 * 60)
    s = datetime.strptime(rows[i]["start_time"], "%Y-%m-%d %H:%M")
    rows[i]["end_time"] = (s + timedelta(minutes=extra)).strftime("%Y-%m-%d %H:%M")
    rows[i]["duration_min"] = extra
for i in take(3):                      # clock glitches: end before start
    s = datetime.strptime(rows[i]["start_time"], "%Y-%m-%d %H:%M")
    back = rng.randint(3, 40)
    rows[i]["end_time"] = (s - timedelta(minutes=back)).strftime("%Y-%m-%d %H:%M")
    rows[i]["duration_min"] = -back
for i in take(12):                     # bike never returned
    rows[i]["end_time"] = ""; rows[i]["end_station"] = ""; rows[i]["duration_min"] = ""; rows[i]["distance_km"] = ""
for i in take(64):                     # rider type not recorded
    rows[i]["rider_type"] = ""
for i in take(18):                     # a few casual riders typed in capitals by an old kiosk
    if rows[i]["rider_type"] == "casual":
        rows[i]["rider_type"] = "Casual"
for i in take(130):                    # an old kiosk wrote dates day-first
    for k in ("start_time", "end_time"):
        if rows[i][k]:
            rows[i][k] = datetime.strptime(rows[i][k], "%Y-%m-%d %H:%M").strftime("%d/%m/%Y %H:%M")
dups = [dict(rows[i]) for i in take(35)]  # sent twice by the app
for r in dups:
    j = next(k for k, x in enumerate(rows) if x["trip_id"] == r["trip_id"])
    rows.insert(j + 1, r)

with open(os.path.join(OUT, "trips.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)

# ---------------------------------------------------------------- candidate sites
SITES = [
    ("S1", "Harbour City Hospital", "Hillcrest", 2600, 3900, 1.4, 68000),
    ("S2", "Southgate Train Station", "Southgate", 3100, 1200, 0.9, 61000),
    ("S3", "Central Bus Interchange", "Old Town", 1900, 5200, 0.4, 72000),
    ("S4", "Eastport Marina", "Eastport", 1400, 600, 0.7, 58000),
    ("S5", "Uni Sports Centre", "University", 900, 700, 0.5, 52000),
    ("S6", "Northbank High School", "Northbank", 2200, 300, 0.8, 55000),
    ("S7", "Lighthouse Lookout", "Eastport", 300, 50, 1.6, 64000),
    ("S8", "Westside Industrial Estate", "Westside", 400, 2800, 3.2, 79000),
]
with open(os.path.join(OUT, "candidate_sites.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["site_id", "site", "suburb", "residents_within_500m", "jobs_within_500m", "nearest_station_km", "install_cost_aud"])
    w.writerows(SITES)

# ---------------------------------------------------------------- feedback (documents, not a table)
NAME = {s[0]: s[1] for s in STATIONS}
REQ = {"Harbour City Hospital": 23, "Southgate Train Station": 18, "Central Bus Interchange": 14, "Eastport Marina": 9,
       "Uni Sports Centre": 7, "Lighthouse Lookout": 6, "Northbank High School": 5, "Westside Industrial Estate": 3}
REQ_TEXT = [
    "Please put a station at {p}. I'd ride every day if there was one.",
    "Any plans for {p}? Nearest dock is too far to walk.",
    "A station at {p} would be great, lots of people there would use it.",
    "Would love a dock near {p}.",
    "We need bikes at {p}!",
]
FULL_TEXT = ["{s} was full again, had to ride to another station to drop the bike.",
             "Couldn't dock at {s}, every spot taken. Added 10 minutes to my trip.",
             "{s} is always full on weekends.",
             "Full dock at {s} at 5pm. Please add more docks."]
EMPTY_TEXT = ["No bikes at {s} at 8am, again.", "{s} was empty when I needed a bike for work.",
              "Empty station at {s}. Had to walk."]
BIKE_TEXT = ["Brakes on my bike were squeaky.", "Chain came off halfway.", "Seat wouldn't stay up.",
             "E-bike battery was nearly flat.", "Flat tyre on the bike I got at {s}."]
APP_TEXT = ["The app logged me out mid-ride.", "Payment failed twice in the app.", "App map showed bikes that weren't there.",
            "Unlocking took ages in the app."]
GOOD_TEXT = ["Love it, so much easier than driving.", "Great way to get to work.", "E-bikes make the hill to Hillcrest easy!",
             "Ride along the harbour was beautiful.", "Cheap, quick and fun.", "Best thing the council has done."]
FULL_AT = ["HC01"] * 9 + ["HC06"] * 5 + ["HC09"] * 4 + ["HC11"] * 4 + ["HC03"] * 2 + ["HC18"]
EMPTY_AT = ["HC09"] * 5 + ["HC08"] * 4 + ["HC06"] * 3 + ["HC13"] * 2 + ["HC15"] * 2
AGES = ["16-24", "25-34", "35-44", "45-54", "55-64", "65+"]
AGE_W = [24, 30, 20, 13, 8, 5]

items = []
for place, k in REQ.items():
    for _ in range(k):
        items.append(("request", place))
kinds = ["full"] * 46 + ["empty"] * 30 + ["bike"] * 42 + ["app"] * 30 + ["good"] * 67
items += [(k, None) for k in kinds]
rng.shuffle(items)
feedback = []
for n, (kind, place) in enumerate(items, start=1):
    d = days[rng.randrange(365)]
    doc = {"id": f"F{n:04d}", "date": d.isoformat()}
    st = None
    if kind == "full":
        st = rng.choice(FULL_AT); text = rng.choice(FULL_TEXT).format(s=NAME[st]); rating = rng.choice([1, 2, 2, 3]); tags = ["dock full"]
    elif kind == "empty":
        st = rng.choice(EMPTY_AT); text = rng.choice(EMPTY_TEXT).format(s=NAME[st]); rating = rng.choice([1, 2, 2, 3]); tags = ["no bikes"]
    elif kind == "bike":
        st = rng.choice(SID); text = rng.choice(BIKE_TEXT).format(s=NAME[st]); rating = rng.choice([2, 3, 3, 4]); tags = ["bike fault"]
    elif kind == "app":
        text = rng.choice(APP_TEXT); rating = rng.choice([1, 2, 3]); tags = ["app"]
    elif kind == "good":
        st = rng.choice(SID) if rng.random() < 0.5 else None; text = rng.choice(GOOD_TEXT); rating = rng.choice([4, 5, 5, 5]); tags = ["praise"]
    else:
        text = rng.choice(REQ_TEXT).format(p=place); rating = rng.choice([3, 4, 4, 5]); tags = ["new station"]
    if st:
        doc["station"] = st
    doc["rating"] = rating
    doc["comment"] = text
    doc["tags"] = tags
    rider = {"type": rng.choice(["member", "member", "casual"])}
    if rng.random() < 0.8:
        rider["age_group"] = rng.choices(AGES, weights=AGE_W)[0]
    doc["rider"] = rider
    if place:
        doc["requested_site"] = place
    if rng.random() < 0.15 and rating <= 2:
        doc["reply"] = {"by": "Harbour City Bike Share", "text": "Sorry about that, we've passed this on to the team."}
    feedback.append(doc)
feedback.sort(key=lambda x: x["date"])
for n, doc in enumerate(feedback, start=1):
    doc["id"] = f"F{n:04d}"
with open(os.path.join(OUT, "feedback.json"), "w") as f:
    json.dump(feedback, f, indent=1)

print(len(rows), "trip rows,", len(feedback), "feedback docs")
