# OSM-Abgleich Deutschland

Wo OpenStreetMap in Deutschland neben offenen amtlichen Daten noch Lücken hat, Kreis für Kreis. Hausnummern, Haltestellen, Arztpraxen, Postfilialen, Kitas und Krankenhäuser, mit Listen zum Weiterarbeiten und den Skripten, mit denen sich alles nachrechnen lässt.

**Stand:** OpenStreetMap 26.11.2026 (Geofabrik, 21:21 UTC), DELFI-Fahrplan 23.11.2026, INKAR 2025, Zensus 2022, Krankenhausverzeichnis 2024. Die Liste der verklebten Landnutzungsflächen und die Stadtteil-Liste sind auf dem Stand OpenStreetMap 13.12.2026 (Geofabrik, 21:20 UTC).

Entstanden ist das beim Bau von [WohnData](https://wohn-data.de), einem Wohnlagen-Check, der auf OSM aufbaut. Die ausführliche Erklärung steht im [OSM-Tagebuch](https://www.openstreetmap.org/user/Adrian%20Joswowitz-Niemierski/diary/409731).

## Die wichtigsten Ergebnisse

- **Hausnummern:** 1,4 Millionen Einwohner haben in ihrer 100-Meter-Zelle und den acht Nachbarzellen keine Adresse in OSM. Bei 97 Prozent von ihnen ist in der eigenen Zelle schon ein Gebäude gezeichnet. Am größten ist die Lücke in Niederbayern und der Oberpfalz.
- **Haltestellen:** Von 239.511 angefahrenen Haltestellen im DELFI-Fahrplan liegen 91 Prozent in 100 Metern an einem Haltestellen-Objekt in OSM. 21.797 nicht.
- **Krankenhäuser:** 316 Standorte mit Notfallversorgung nach dem Krankenhausverzeichnis haben in OSM kein `emergency`-Tag. Acht geschlossene Häuser oder Notaufnahmen stehen noch ganz oder teilweise als offen in OSM.
- **Stadtteile:** Von den 190 Städten ab 50.000 Einwohnern haben 140 ihre Stadtteile, Ortsteile oder Bezirke in OSM fast vollständig (mindestens 80 Prozent der Fläche auf `admin_level` 9 oder 10). Bei den übrigen 50 sind die Hauptsatzungen gelesen. In 17 Städten gliedert die Satzung das Stadtgebiet und OSM hat davon nichts oder nur einen Teil, in 9 passt OSM zur Satzung und in 17 kennt die Satzung keine Gliederung.
- **Arztpraxen, Post, Kitas:** 15 Kreise mit 2,1 Mio. Einwohnern haben in OSM weniger als halb so viele Arztpraxen wie im Bundesschnitt, bei der Post sind es 19 Kreise mit 2,3 Mio. Einwohnern. Kitas sind zu 85 Prozent erfasst.

![Haltestellen](karten/haltestellen_kreise.png)

## Listen

| Datei | Inhalt |
|---|---|
| `listen/haltestellen_ohne_osm.csv` | Haltestellen aus dem Fahrplan ohne Haltestellen-Objekt in OSM in 100 m, mit Entfernung zum nächsten Objekt, Verkehrsart und der Zahl der Fahrten von Montag bis Freitag (`fahrten_mo_fr`) |
| `listen/haltestellen_kreise.csv` | Anteil je Kreis |
| `listen/adressluecken_zellen.csv` | bewohnte 100-m-Zellen ohne Hausnummer in der 3x3-Nachbarschaft, mit Zahl der Gebäude in der Zelle |
| `listen/adressluecken_kreise.csv`, `adressluecken_laender.csv` | Anteile je Kreis und Land |
| `listen/krankenhaeuser_ohne_emergency.csv` | Standorte mit Notfallstufe 1 bis 3, deren OSM-Objekt kein `emergency`-Tag hat |
| `listen/krankenhaeuser_emergency_no.csv` | dasselbe mit `emergency=no` |
| `listen/krankenhaeuser_ohne_osm.csv` | Standorte ohne Krankenhaus-Objekt in OSM in 250 m |
| `listen/krankenhaeuser_geschlossen_in_osm.csv` | geschlossene Häuser oder Notaufnahmen, die in OSM noch offen aussehen, mit Quellen |
| `listen/kita_paare.csv` | Paare von `amenity=kindergarten` unter 25 m Abstand |
| `listen/abdeckung_kreise.csv` | Zählung und Index je Kreis für Apotheken, Kitas, Post und Arztpraxen |
| `listen/supermarkt_marken.csv` | Supermärkte nach `brand` |
| `listen/landuse_verklebt.csv`, `.geojson` | große `landuse=farmland/meadow/grass` und `natural=grassland`, die mit Straßen, Gewässern oder Verwaltungsgrenzen verklebt sind, mit Kreis und Gemeinde. Das GeoJSON lässt sich direkt in JOSM öffnen |
| `listen/stadtteile_staedte.csv` | die 190 Städte ab 50.000 Einwohnern mit der Abdeckung durch `admin_level` 9 und 10. Für die 50 nicht vollständigen Städte zusätzlich die vorhandenen Relationen, was die Hauptsatzung festlegt, wo ihre Grenzen veröffentlicht sind, welches empfohlene `admin_level` und der nächste Schritt |
| `listen/stadtteile_gemarkungen/` | Gemarkungen aus dem Liegenschaftskataster für 11 Städte in NRW und Niedersachsen, als GeoJSON für JOSM. Viele Ortsteile sind frühere Gemeinden und haben deren Grenze als Gemarkung behalten. Ihre Lizenzen erlauben die Übernahme in OSM. Gleicher Name heißt aber nicht gleiche Grenze, also immer mit der Satzung vergleichen |
| `listen/stadtteile_feinere_ebene.csv` | 34 Städte, in denen Level 10 unter einem Teil der Level-9-Bezirke angefangen ist und unter anderen fehlt, je Bezirk mit Relation, Zahl und Abdeckung der Level-10-Flächen. Ein Bezirk ohne Level 10 kann richtig sein, wenn er nur aus einem Ort besteht |
| `listen/stadtteile_wiki_zeilen.txt` | fertige Tabellenzeilen für die Wiki-Seite [DE:Grenze/Satzungen](https://wiki.openstreetmap.org/wiki/DE:Grenze/Satzungen) |

Was in OSM an Apotheken, Ärzten, Kitas und Krankenhäusern schon eingetragen ist, zeigt [Wambachers OSM-Karte](https://mp.wambachers-osm.website/) mit eigenen Layern und täglich aktuellen Daten. Zusammen mit den Listen hier sieht man schnell, wo sich das Nacharbeiten lohnt.

Für Haltestellen findet [Osmose](https://osmose.openstreetmap.fr/de/issues/open?item=8300&source=33074&class=50) auf Mapillary-Bildern Bushaltestellen, die in OSM fehlen.

In der Haltestellenliste lohnt es sich, nach `fahrten_mo_fr` zu sortieren und oben anzufangen. Wo viele Fahrten halten, steht fast sicher eine Haltestelle. Bei Punkten mit wenigen oder gar keinen Fahrten lohnt ein genauerer Blick, darunter sind zum Beispiel Ersatzhaltestellen für Baustellen, die nur zeitweise bedient werden.

**Bitte nichts aus den amtlichen Daten oder dem Fahrplan in OSM kopieren.** Die Listen sind Hinweise, wo sich ein Blick vor Ort oder auf Luftbilder lohnt. Positionen im Fahrplan und Adressen im Krankenhausverzeichnis können ungenau sein, und manche Haltestelle dient nur dem Schulbus oder dem Rufbus.

Wer eine Liste abgearbeitet hat oder einen Fehler darin findet, kann gern ein Issue anlegen. Die Listen werden nach einem neuen OSM-Stand gelegentlich neu gerechnet.

## Nachrechnen

Python 3.11 oder neuer mit `osmium`, `pandas`, `geopandas`, `pyproj`, `scipy` und `openpyxl`, dazu das Programm `osmium-tool`. Für die PNG-Karten zusätzlich `playwright` mit Chromium, sonst entstehen nur SVG-Dateien.

```bash
skripte/00_extract.sh germany-latest.osm.pbf extrakte/
export OSM_POI=extrakte/poi.osm.pbf OSM_ADDR=extrakte/addr.osm.pbf OSM_BUILDINGS=extrakte/buildings.osm.pbf
export VG250=vg250_01-01.utm32s.shape.ebenen.zip
export ZENSUS_POP=Zensus2022_Bevoelkerungszahl_100m-Gitter.csv
export DELFI_GTFS=20261123_fahrplaene_gesamtdeutschland_gtfs.zip
export OSM_LANDUSE=extrakte/landuse.osm.pbf OSM_LINES=extrakte/lines.osm.pbf OSM_BOUNDARIES=extrakte/boundaries.osm.pbf
cd skripte
python 10_abdeckung_kreise.py && python 20_adressen.py && python 30_haltestellen.py && python 31_haltestellen_fahrten.py
python 40_krankenhaeuser.py && python 50_kita_paare.py && python 60_karten.py
python 70_landuse_verklebt.py
python 80_stadtteile.py && python 81_gemarkungen.py && python 82_feinere_ebene.py
```

Die Adress- und die Gebäudeauswertung brauchen etwa 6 GB Arbeitsspeicher.

Quellen der Eingangsdaten:

- OSM: [download.geofabrik.de](https://download.geofabrik.de/europe/germany.html)
- VG250: [BKG Open Data](https://gdz.bkg.bund.de/index.php/default/open-data/verwaltungsgebiete-1-250-000-ebenen-stand-01-01-vg250-ebenen-01-01.html)
- Zensus 2022 im 100-m-Gitter: [destatis.de](https://www.destatis.de/DE/Themen/Gesellschaft-Umwelt/Bevoelkerung/Zensus2022/_inhalt.html)
- DELFI-Fahrplan: [opendata-oepnv.de](https://www.opendata-oepnv.de) (Anmeldung nötig)
- INKAR: [inkar.de](https://www.inkar.de). Die verwendeten Kreiswerte liegen in `daten/inkar_kreise.csv`.
- Krankenhausverzeichnis: [destatis.de](https://www.destatis.de). Die Standorte mit Notfallstufe und ihrer Verortung liegen in `daten/krankenhaeuser_notfallstufe.csv`, die Schließungen mit Quellen in `daten/krankenhaus_schliessungen.csv`.

## Methode in Kürze

- Jedes OSM-Objekt zählt einmal, als Knoten oder als Mittelpunkt von Weg oder Fläche.
- Der Kreis-Index ist (OSM / amtlich im Kreis) geteilt durch (OSM / amtlich bundesweit). 1 ist der Bundesschnitt, 0,5 die Hälfte. Arztpraxen werden zweimal verglichen, mit Hausärzten und mit allen Ärzten, weil es keine amtliche Zahl der Praxen gibt.
- Haltestellen: Steige mit derselben Haltestellen-ID (DHID, erste drei Teile) sind eine Haltestelle. Gezählt sind nur Steige, die im Fahrplan angefahren werden.
- Fahrten je Haltestelle: alle Fahrten, die von Montag, 7., bis Freitag, 11. Dezember 2026 an einem ihrer Steige halten, mit dem Kalender des Fahrplans. Eine Fahrt über zwei Steige derselben Haltestelle zählt einmal. Das Wochenende fehlt, weil am 13. Dezember der Fahrplan wechselt und die Daten vieler Verkehrsunternehmen vorher enden.
- Krankenhäuser: Zuordnung im Umkreis von 250 m, ein Objekt mit `emergency=yes` hat Vorrang.
- Hausnummern: Zellen des Zensus-Gitters, Nachbarschaft 3x3.
- Stadtteile: Eine Relation zählt zu der Stadt, in der ihr innerer Punkt liegt. Die Abdeckung ist der Anteil der Stadtfläche nach VG250, den Relationen mit `admin_level` 9, 10 oder beiden zusammen bedecken. Vollständig heißt mindestens 80 Prozent. Die Einwohnerzahlen in `daten/staedte_ab_50000.csv` sind die Summe des Zensus-2022-Gitters in der Gemeinde. Die Spalten zur Satzung in `daten/stadtteile_satzungen.csv` sind von Hand aus den Hauptsatzungen übertragen, mit Link auf die gelesene Fassung.
- Verklebte Landnutzung: Ein Knoten gilt als verklebt, wenn er auch zu einem `highway`, einem `waterway` oder einem Weg einer Verwaltungsgrenze gehört. Gemeinsame Knoten mit anderen Landnutzungsflächen zählen nicht. Gelistet sind Flächen mit mindestens 25 verklebten Knoten und mindestens 50 ha oder mindestens 30 Mitgliedern.

## Lizenzen

- **Listen** in `listen/`: [Open Database License (ODbL) 1.0](https://opendatacommons.org/licenses/odbl/1-0/), weil sie aus OpenStreetMap abgeleitet sind. Namensnennung: © OpenStreetMap-Mitwirkende, dazu die Quellen unten.
- **Skripte** in `skripte/`: MIT, siehe `LICENSE`.
- **Eingangsdaten** in `daten/`: unter der Lizenz ihrer Quelle.
- **Gemarkungen** in `listen/stadtteile_gemarkungen/`: unter der Lizenz ihrer Quelle, nicht ODbL. NRW: Geobasis NRW, Datenlizenz Deutschland Zero 2.0. Niedersachsen: © GeoBasis-DE/LGLN 2026, CC BY 4.0. Die Nutzung der LGLN-Daten in OSM ist dem LGLN angezeigt, siehe [DE:Niedersachsen/Geoportal](https://wiki.openstreetmap.org/wiki/DE:Niedersachsen/Geoportal).

Quellen und Namensnennung:

- © OpenStreetMap-Mitwirkende, ODbL 1.0
- INKAR, Bundesinstitut für Bau-, Stadt- und Raumforschung (BBSR), Ausgabe 2025, Datenlizenz Deutschland Namensnennung 2.0
- Zensus 2022, Statistische Ämter des Bundes und der Länder, Datenlizenz Deutschland Namensnennung 2.0
- Krankenhausverzeichnis, Statistisches Bundesamt (Destatis), Stand 31.12.2024, Datenlizenz Deutschland Namensnennung 2.0
- Deutschlandweite Fahrplandaten (GTFS), DELFI e.V., CC BY 4.0
- Verwaltungsgebiete VG250, © GeoBasis-DE / BKG, Datenlizenz Deutschland Namensnennung 2.0
- ALKIS vereinfacht, Geobasis NRW, Datenlizenz Deutschland Zero 2.0
- Verwaltungsgrenzen (Gemarkungen), © GeoBasis-DE/LGLN 2026, CC BY 4.0
