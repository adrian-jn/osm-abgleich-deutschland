"""Half-finished finer level: admin_level 10 started under some admin_level 9 districts but not others.

For every city with 50,000+ inhabitants that has both levels, each level 9 district gets the number
of level 10 relations inside it and the share of its area they cover. A city is listed when at least
one district is subdivided and at least one other is not. A district without level 10 can be correct
(a single village needs no second boundary of the same area), so the list is a starting point for
local mappers, not a list of errors.

Inputs: OSM_BOUNDARIES (00_extract.sh), VG250, daten/staedte_ab_50000.csv.
Output: listen/stadtteile_feinere_ebene.csv
"""
import csv
import importlib.util
from pathlib import Path

from shapely.ops import unary_union

from common import OUT

_spec = importlib.util.spec_from_file_location("st", Path(__file__).with_name("80_stadtteile.py"))
st = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(st)


def main() -> None:
    c, s = st.cities(), st.subunits()
    rows = []
    for _, city in c.sort_values("einwohner", key=lambda x: x.astype(int), ascending=False).iterrows():
        inside = s[s.pt.within(city.geometry)]
        l9, l10 = inside[inside.level == "9"], inside[inside.level == "10"]
        if l9.empty or l10.empty:
            continue
        districts = []
        for d in l9.sort_values("name").itertuples():
            kids = l10[l10.pt.within(d.geometry)]
            cov = (unary_union(list(kids.geometry)).intersection(d.geometry).area / d.geometry.area * 100
                   if len(kids) else 0.0)
            districts.append({"stadt": city.stadt, "ags": city.AGS, "bezirk_level9": d.name,
                              "relation": f"r{d.rel}", "level10_anzahl": len(kids),
                              "level10_abdeckung_prozent": round(cov, 1),
                              "level10_namen": "; ".join(sorted(kids.name))})
        split = [d for d in districts if d["level10_anzahl"] > 0]
        if split and len(split) < len(districts):
            rows.extend(districts)
    path = OUT / "stadtteile_feinere_ebene.csv"
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"{len({r['ags'] for r in rows})} cities, {len(rows)} districts -> {path}")


if __name__ == "__main__":
    main()
