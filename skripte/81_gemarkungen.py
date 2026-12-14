"""Gemarkung polygons for the cities in daten/stadtteile_satzungen.csv whose row names an open Gemarkung source.

Many Stadtteile, Ortschaften and Bezirke are the areas of former municipalities, and those usually
survive as Gemarkungen in the cadastre. The files are a starting point for JOSM, to be checked
against the statute: a Gemarkung of the same name is not proof of the same boundary.

Sources (both read on 14.12.2026):
  NRW  ALKIS vereinfacht, ave:KatasterBezirk, https://www.wfs.nrw.de/geobasis/wfs_nw_alkis_vereinfacht,
       Datenlizenz Deutschland Zero 2.0 ("Jede Nutzung ist ohne Einschränkungen oder Bedingungen zulässig").
  NI   LGLN Verwaltungsgrenzen, ms:ni_gemarkungen, https://opendata.lgln.niedersachsen.de/doorman/noauth/verwaltungsgrenzen_wfs,
       CC BY 4.0, source note "© GeoBasis-DE/LGLN 2026"; OSM use notified to the LGLN (wiki DE:Niedersachsen/Geoportal).

Inputs: VG250 (city boundary for the bounding box). Output: listen/stadtteile_gemarkungen/<ags>_<stadt>.geojson
"""
import csv
import io
import re
import urllib.request
import xml.etree.ElementTree as ET

import geopandas as gpd
from shapely.geometry import Polygon
from shapely.ops import unary_union

from common import DATEN, OUT, env

NRW_WFS = "https://www.wfs.nrw.de/geobasis/wfs_nw_alkis_vereinfacht"
NI_WFS = "https://opendata.lgln.niedersachsen.de/doorman/noauth/verwaltungsgrenzen_wfs"
NS = {"g": "http://www.opengis.net/gml/3.2", "w": "http://www.opengis.net/wfs/2.0",
      "a": "http://repository.gdi-de.org/schemas/adv/produkt/alkis-vereinfacht/2.0"}


def city_bounds(ags: str):
    inner = "vg250_01-01.utm32s.shape.ebenen/vg250_ebenen_0101/VG250_GEM.shp"
    g = gpd.read_file(f"zip://{env('VG250')}!{inner}")
    return g[(g.GF == 4) & (g.AGS == ags)].to_crs(25832).total_bounds


def ring(el) -> list:
    v = [float(x) for x in el.find(".//g:posList", NS).text.split()]
    return list(zip(v[0::2], v[1::2]))


def nrw(ags: str) -> gpd.GeoDataFrame:
    x0, y0, x1, y1 = city_bounds(ags)
    parts, start = {}, 0
    while True:
        url = (f"{NRW_WFS}?SERVICE=WFS&VERSION=2.0.0&REQUEST=GetFeature&TYPENAMES=ave:KatasterBezirk"
               f"&COUNT=1000&STARTINDEX={start}&SRSNAME=EPSG:25832&BBOX={x0},{y0},{x1},{y1},urn:ogc:def:crs:EPSG::25832")
        root = ET.fromstring(urllib.request.urlopen(url, timeout=300).read())
        members = root.findall("w:member/a:KatasterBezirk", NS)
        for m in members:
            name = m.findtext("a:ueboname", namespaces=NS)
            if m.findtext("a:gmdschl", namespaces=NS) != ags or not name:
                continue
            key = (name, m.findtext("a:uebobjekt", namespaces=NS) or "")
            for pg in m.iter(f"{{{NS['g']}}}Polygon"):
                holes = [ring(i) for i in pg.findall("g:interior", NS)]
                parts.setdefault(key, []).append(Polygon(ring(pg.find("g:exterior", NS)), holes))
        if len(members) < 1000:
            break
        start += 1000
    rows = [{"gemarkung": n, "gemarkungsschluessel": k, "geometry": unary_union(p).buffer(0)} for (n, k), p in parts.items()]
    g = gpd.GeoDataFrame(rows, crs=25832)
    g["quelle"] = "Geobasis NRW, ALKIS vereinfacht (KatasterBezirk), dl-de/zero-2.0"
    return g


def ni(ags: str) -> gpd.GeoDataFrame:
    x0, y0, x1, y1 = city_bounds(ags)
    url = (f"{NI_WFS}?SERVICE=WFS&VERSION=2.0.0&REQUEST=GetFeature&TYPENAMES=ms:ni_gemarkungen&COUNT=500"
           f"&BBOX={x0},{y0},{x1},{y1},urn:ogc:def:crs:EPSG::25832")
    g = gpd.read_file(io.BytesIO(urllib.request.urlopen(url, timeout=300).read())).set_crs(25832, allow_override=True)
    g = g[g["gem"].astype(str) == ags]
    g = g.rename(columns={"gema": "gemarkungsschluessel"})[["gemarkung", "gemarkungsschluessel", "geometry"]]
    g["quelle"] = "© GeoBasis-DE/LGLN 2026, CC BY 4.0"
    return g


def main() -> None:
    target = OUT / "stadtteile_gemarkungen"
    target.mkdir(exist_ok=True)
    for r in csv.DictReader(open(DATEN / "stadtteile_satzungen.csv")):
        src = r["offene_geometrie"]
        fetch = nrw if src.startswith("ALKIS-Gemarkungen NRW") else ni if src.startswith("Gemarkungen LGLN") else None
        if fetch is None:
            continue
        g = fetch(r["ags"]).to_crs(4326).sort_values("gemarkung")
        g["stadt"] = r["stadt"]
        slug = re.sub(r"[^a-z0-9]+", "_", r["stadt"].lower().translate(str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss"}))).strip("_")
        g.to_file(target / f"{r['ags']}_{slug}.geojson", driver="GeoJSON", COORDINATE_PRECISION=7)
        print(r["stadt"], len(g), ", ".join(g.gemarkung))


if __name__ == "__main__":
    main()
