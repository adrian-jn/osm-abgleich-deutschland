"""How often a bus stops at each stop of the list, so mappers can start with
the stops that are certainly in use.

Adds one column to listen/haltestellen_ohne_osm.csv (written by
30_haltestellen.py), counted from the same DELFI timetable:

    fahrten_mo_fr   trips that stop there from Monday 7 to Friday 11 December
                    2026 (no school holidays in any Land); a trip calling at
                    two platforms of the same stop counts once, a trip from
                    frequencies.txt counts once per run

Why these five days: the timetable changes on Sunday 13 December and many
operators' data in this feed ends on 11 or 12 December, so a weekend or a
"last day served" would measure the feed, not the stop.

A stop with very few trips is not necessarily wrong, and one with many is
not necessarily right. The numbers only help decide where to look first.
"""
import zipfile
from datetime import date, timedelta

import numpy as np
import pandas as pd

from common import OUT, env

WEEK = [date(2026, 12, 7) + timedelta(days=i) for i in range(5)]
DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]

path = OUT / "haltestellen_ohne_osm.csv"
lst = pd.read_csv(path, dtype={"ars5": str})
lst = lst.drop(columns=[c for c in ("fahrten_mo_fr", "fahrten_woche", "davon_wochenende", "erster_tag", "letzter_tag")
                        if c in lst.columns])
areas = set(lst.dhid)

z = zipfile.ZipFile(env("DELFI_GTFS"))

# Service days: calendar.txt weekdays within start/end, then calendar_dates.txt
# additions (1) and removals (2).
cal = pd.read_csv(z.open("calendar.txt"), dtype=str)
first = pd.to_datetime(cal.start_date.min()).date()
last = pd.to_datetime(cal.end_date.max()).date()
span = [first + timedelta(days=i) for i in range((last - first).days + 1)]
idx = {d: i for i, d in enumerate(span)}
active: dict[str, np.ndarray] = {}
for r in cal.itertuples(index=False):
    a = np.zeros(len(span), dtype=bool)
    s, e = pd.to_datetime(r.start_date).date(), pd.to_datetime(r.end_date).date()
    for d in span:
        if s <= d <= e and getattr(r, DAYS[d.weekday()]) == "1":
            a[idx[d]] = True
    active[r.service_id] = a
cd = pd.read_csv(z.open("calendar_dates.txt"), dtype=str)
for r in cd.itertuples(index=False):
    d = pd.to_datetime(r.date).date()
    if d not in idx:
        continue
    a = active.setdefault(r.service_id, np.zeros(len(span), dtype=bool))
    a[idx[d]] = r.exception_type == "1"
week = np.array([idx[d] for d in WEEK])
svc = pd.DataFrame({
    "service_id": list(active),
    "w": [int(a[week].sum()) for a in active.values()],
})

# Trips that call at a platform of a listed stop.
pairs = []
for ch in pd.read_csv(z.open("stop_times.txt"), usecols=["trip_id", "stop_id"], dtype=str, chunksize=5_000_000):
    ch["dhid"] = ch.stop_id.str.split(":").str[:3].str.join(":")
    pairs.append(ch.loc[ch.dhid.isin(areas), ["trip_id", "dhid"]].drop_duplicates())
pairs = pd.concat(pairs).drop_duplicates()
trips = pd.read_csv(z.open("trips.txt"), dtype=str, usecols=["trip_id", "service_id"])
# A trip in frequencies.txt runs every headway_secs between start and end
# (exact_times or not, the count is the same): it stands for that many runs.
freq = pd.read_csv(z.open("frequencies.txt"), dtype=str)


def secs(hms: str) -> int:
    h, m, s_ = (int(x) for x in hms.split(":"))
    return h * 3600 + m * 60 + s_


runs = {}
for r in freq.itertuples(index=False):
    n = max(1, -(-(secs(r.end_time) - secs(r.start_time)) // int(r.headway_secs)))
    runs[r.trip_id] = runs.get(r.trip_id, 0) + n
t = pairs.merge(trips, on="trip_id").merge(svc, on="service_id")
t["runs"] = t.trip_id.map(runs).fillna(1).astype(int)
t["w"] *= t.runs
g = t.groupby("dhid").agg(fahrten_mo_fr=("w", "sum"))
out = lst.merge(g, left_on="dhid", right_index=True, how="left")
out["fahrten_mo_fr"] = out.fahrten_mo_fr.fillna(0).astype(int)
out.to_csv(path, index=False)

w = out.fahrten_mo_fr
print(f"{len(out)} stops; trips in the week {WEEK[0]}..{WEEK[-1]}: "
      f"0: {(w == 0).sum()}, 1-9: {((w >= 1) & (w <= 9)).sum()}, 10-49: {((w >= 10) & (w <= 49)).sum()}, "
      f"50-199: {((w >= 50) & (w <= 199)).sum()}, 200+: {(w >= 200).sum()}; median {w.median():.0f}")
