# Echte Orte aus offenen Geodaten

Erfahrungen aus einem begehbaren 3D-Modell echter Dörfer (Deutschland, Daten der Landesvermessung und OpenStreetMap). Vieles gilt auch für erfundene große Landschaften.

## Daten
- Nützlich: Geländemodell 1 m, Oberflächenmodell (Baum- und Haushöhen), Luftbild, Infrarotbild (Vegetation, Wasser), 3D-Gebäude LoD2, Kataster, OpenStreetMap (Wege, Brücken, Haltestellen), Laserscan (Zäune, Einzelbäume, Leitungen).
- Lokale Koordinaten in Metern ab einer Gebietsecke, +X Ost, +Z Süd. Große UTM-Zahlen nie in `float` rechnen: erst als `double` abziehen.
- Quellen zusammenführen statt einer vertrauen: Wasser nur, wo Bild **und** Kataster es sagen; sonst werden Schatten und Asphalt zu Teichen. Haltestellen: Lage aus OSM, Linien vom Verkehrsverbund.
- Was geschätzt ist, in der Doku als geschätzt führen (Wandfarben, Fenster, Rückseiten) und dem Nutzer sagen.
- Lizenzen je Quelle prüfen, Nachweis ins Programm **und** in die LIESMICH. Bei Fotos Urheber, Lizenz und Link pro Bild speichern. Street View und ähnliche Dienste sind keine freie Quelle.

## Herunterladen
- Vor großen Downloads den Nutzer fragen: Datei, Quelle, Größe.
- Jede Anfrage mit eigener Zeitgrenze (z. B. 30 s), wenigen Wiederholungen mit wachsender Pause und Abbruch per Esc. Die Standardgrenze eines HTTP-Clients ist oft viel zu lang, das Programm wirkt dann eingefroren.
- Erst in eine Nebendatei schreiben, dann umbenennen. Sonst gilt nach einem Abbruch eine halbe Datei als fertig.
- Fehlt ein Zusatzdienst, muss der Rest trotzdem laden; Fehlendes später nachladen können.

## Darstellung
- Luftbilder enthalten Schatten: herausrechnen, sonst gibt es doppelte Schatten.
- Nahes Gras, Fahrbahn und Waldboden aus Mustern, Ferne aus dem Luftbild, weich überblenden.
- Echte Fotos auf Hauswände: Wand aus vier Punkten entzerren oder die Kamera aus bekannten Hausecken berechnen, Störendes überdecken, als Bild über die Lage der Wand zuordnen. Das hebt den Wiedererkennungswert mehr als jede weitere Geometrie. Ein unlesbares Bild darf nie die Wand verschwinden lassen.
- Startpunkt: Straße mit den meisten Häusern ringsum, Blick die Straße entlang. Die Gebietsmitte ist oft Wald oder Acker.
