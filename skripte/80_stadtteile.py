"""Stadtteil boundaries (admin_level 9 and 10) in the 190 cities with 50,000+ inhabitants.

For every city: how much of its area OSM covers with admin_level 9 and 10 relations, and for the
cities below 80 % the relations that exist, merged with the hand-checked statute table
daten/stadtteile_satzungen.csv (what the Hauptsatzung defines, where its boundaries are published,
which open geometry helps, and the next step).

Inputs: OSM_BOUNDARIES (00_extract.sh), VG250, daten/staedte_ab_50000.csv.
Outputs: listen/stadtteile_staedte.csv, listen/stadtteile_zusammenfassung.json, and
listen/stadtteile_wiki_zeilen.txt (rows for the table on the wiki page DE:Grenze/Satzungen).
"""
import csv
import json
import subprocess
import tempfile
from pathlib import Path

import geopandas as gpd
from shapely.geometry import shape
from shapely.ops import unary_union

from common import DATEN, OUT, env

FULL = 80.0  # percent of the city area covered on one level, or on 9 and 10 together


def cities() -> gpd.GeoDataFrame:
    want = {r["ags"]: r for r in csv.DictReader(open(DATEN / "staedte_ab_50000.csv"))}
    inner = "vg250_01-01.utm32s.shape.ebenen/vg250_ebenen_0101/VG250_GEM.shp"
    g = gpd.read_file(f"zip://{env('VG250')}!{inner}")
    g = g[(g.GF == 4) & g.AGS.isin(want)].dissolve(by="AGS").reset_index()[["AGS", "geometry"]]
    g = g.to_crs(25832)
    for col in ("stadt", "land", "einwohner"):
        g[col] = g.AGS.map(lambda a: want[a][col])
    return g


def subunits() -> gpd.GeoDataFrame:
    with tempfile.TemporaryDirectory() as tmp:
        seq = Path(tmp) / "b.geojsonseq"
        subprocess.run(["osmium", "export", "-f", "geojsonseq", "--geometry-types=polygon", "-a", "type,id",
                        "-o", str(seq), env("OSM_BOUNDARIES")], check=True)
        rows = []
        for line in open(seq):
            f = json.loads(line.lstrip("\x1e"))
            p = f["properties"]
            if p.get("@type") == "relation" and p.get("admin_level") in ("9", "10"):
                rows.append({"level": p["admin_level"], "name": p.get("name", ""), "rel": p["@id"],
                             "geometry": shape(f["geometry"])})
    s = gpd.GeoDataFrame(rows, crs=4326).to_crs(25832)
    s["pt"] = s.geometry.representative_point()
    return s


def main() -> None:
    c, s = cities(), subunits()
    checked = {r["ags"]: r for r in csv.DictReader(open(DATEN / "stadtteile_satzungen.csv"))}
    out = []
    for _, city in c.sort_values("einwohner", key=lambda x: x.astype(int), ascending=False).iterrows():
        inside = s[s.pt.within(city.geometry)]
        area = city.geometry.area
        cov = {}
        for key, sel in (("9", inside.level == "9"), ("10", inside.level == "10"), ("9_10", inside.level != "")):
            part = inside[sel]
            cov[key] = round(unary_union(list(part.geometry)).intersection(city.geometry).area / area * 100, 1) if len(part) else 0.0
        n9, n10 = int((inside.level == "9").sum()), int((inside.level == "10").sum())
        full = (cov["9"] >= FULL and n9 >= 3) or (cov["10"] >= FULL and n10 >= 3) or cov["9_10"] >= FULL
        row = {"stadt": city.stadt, "land": city.land, "ags": city.AGS, "einwohner": int(city.einwohner),
               "osm_level9": n9, "abdeckung9_prozent": cov["9"], "osm_level10": n10, "abdeckung10_prozent": cov["10"],
               "abdeckung_9_und_10_prozent": cov["9_10"], "vollstaendig": "ja" if full else "nein",
               "osm_relationen": "" if full else "; ".join(
                   f"{r.name} (L{r.level}, r{r.rel})" for r in inside.sort_values(["level", "name"]).itertuples())}
        extra = checked.get(city.AGS, {})
        for k in ("status", "einheiten_laut_satzung", "admin_level", "satzung", "grenzen_laut_satzung",
                  "offene_geometrie", "naechster_schritt"):
            row[k] = extra.get(k, "")
        out.append(row)
    with open(OUT / "stadtteile_staedte.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    gaps = [r for r in out if r["vollstaendig"] == "nein"]
    summary = {"staedte": len(out), "vollstaendig": len(out) - len(gaps), "nicht_vollstaendig": len(gaps),
               "nach_status": {k: sum(1 for r in gaps if r["status"] == k) for k in
                               ("luecke", "passt", "keine_gliederung", "unklar", "nicht_geprueft", "")}}
    json.dump(summary, open(OUT / "stadtteile_zusammenfassung.json", "w"), ensure_ascii=False, indent=1)
    print(json.dumps(summary, ensure_ascii=False))
    wiki_rows(checked.values())


def wiki_rows(rows) -> None:
    lines = ["<!-- Zeilen für die Tabelle auf https://wiki.openstreetmap.org/wiki/DE:Grenze/Satzungen -->"]
    for r in sorted((r for r in rows if r["status"] == "luecke"), key=lambda r: r["stadt"]):
        url = r["satzung"].split(" ")[0]
        label = "Straßenverzeichnis, Anlage zur Hauptsatzung" if "Strassenverzeichnis" in url else "Hauptsatzung"
        link = f"[{url} {label}]" if url.startswith("http") else r["satzung"]
        lines += ["|-", f"| {r['stadt']} || {link} || {r['einheiten_laut_satzung']}. {r['grenzen_laut_satzung']}. || ~~~~"]
    (OUT / "stadtteile_wiki_zeilen.txt").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
