# Rendering-, Shader- und Kamera-Fallen (Godot 4, Forward+)

## Transparente Overlays
- Reihenfolge transparenter Flächen über `render_priority` festlegen (z. B. Nebel 120, Dunst 121, Regenbogen 125, Sternschnuppe 126). Eine Schicht „unsichtbar“? Meist liegt sie unter einer anderen.
- Kameragebundene Effekte (Sternschnuppe, Regenbogen) als Quads im Kameraraum; im Perspektivmodus stattdessen als `top_level`-Objekte weit entfernt in der Welt, sonst verzerren sie oder kleben am Bild.
- `Basis.scaled()` skaliert global. Für „ausrichten, dann skalieren“: `Basis.looking_at(dir, up) * Basis.from_scale(s)`.

## Himmel (Sky-Shader)
- Sonnen-/Mondscheiben über die Sehnenlänge `length(d - dir)` zeichnen, nicht über `dot(d, dir)` nahe 1 – Präzisionsverlust ergibt Vielecke.
- `AT_CUBEMAP_PASS` nur den Verlauf zeichnen lassen (Licht/Reflexe), Details nur im Hauptpass.
- Jede Parameteränderung rendert die Sky-Radiance neu: Updates drosseln (z. B. nur alle 2 s, jedes Bild nur, wenn der Himmel sichtbar ist), `radiance_size` klein halten.
- Ziehende Wolken (`TIME` im Sky-Shader) erneuern die Radiance dauernd. `process_mode = REALTIME` verlangt `radiance_size = 256`. Gemessen: im Dorf und Wald kaum ein Unterschied, bei viel freiem Himmel rund 12–14 % weniger FPS.
- Wolken günstig: eine Ebene `dir.xz / (dir.y + 0.1)`, drei Oktaven einer nahtlosen Rauschtextur, Schwellwert = Bewölkung, zweite Probe Richtung Sonne für die Schattenseite, zum Horizont ausblenden. Geschlossene Decke braucht zusätzliche Helligkeitsstruktur, sonst ist sie eine graue Fläche.
- Schleierwolken nicht stark strecken oder verzerren: Sie laufen sonst als Strahlen zum Horizont oder sehen aus wie Rauch.

## Tageszeiten
- Farben als Tabelle nach **Sonnenhöhe** statt nach Uhrzeit (etwa −14°, −7°, −1°, 4°, 14°, 35°) und dazwischen mischen: Himmel, Horizont, Wolken, Licht, Umgebung. Die oberste Stufe ist der Tag, auf den alle Materialien abgestimmt sind; so ändert der Umbau das gewohnte Bild nicht.
- Eine `DirectionalLight3D` genügt: tags Sonne, nachts Mond, Wechsel bei −1°, wo ihre Stärke 0 ist.
- `fog_light_color` immer gleich der Horizontfarbe setzen, sonst hebt sich die Ferne als Kante ab.
- Nacht heller machen, als es realistisch wäre (blaues Umgebungslicht, Mond um 0,3), sonst sieht man nichts.
- `Label3D` ist ab Werk unbeleuchtet und leuchtet nachts: `shaded = true`.
- Zu viele „Sonnen/Monde“ auf einem Bild? Erst prüfen, ob es nicht Partikel nahe der Kamera sind (Glühwürmchen) → `distance_fade` im Partikelmaterial.

## Ortho ↔ Perspektive
- Isometrische Ortho-Kamera, die beim Herunterkippen zur Perspektive wird: FOV und Abstand so koppeln, dass die sichtbare Höhe an der Figur gleich bleibt (`dist = (zoom/2)/tan(fov/2)`).
- Im Shader Perspektive erkennen: `PROJECTION_MATRIX[3][3] < 0.5`.
- Kameraarm gegen das Terrain kürzen (Linie abtasten), sonst steckt die Kamera im Hügel.
- Alles, was „sichtbaren Boden“ braucht (LOD, Wind, Tiere), über eine gemeinsame Funktion holen, die beide Modi kennt.

## Bildschirm-Nebel / Erkundungsnebel
- Rauschen für Himmelspixel aus der **Blickrichtung**, nicht aus Weltpositionen der Fernebene (ergibt senkrechte Streifen).
- Flach betrachtet werden Löcher einer Erkundungsmaske über dem Meer zu blauen Ellipsen; über Wasser stattdessen Entfernungsdunst verwenden.
- Bäume, die durch dünnen Nebel „geistern“: Nebel ab einer Entfernung deckend machen.

## Flimmern / Z-Fighting
- Shader, die mit `filter_linear_mipmap` sampeln, brauchen Texturen mit `mipmaps/generate=true` in der `.import`-Datei. Ohne Mipmaps flimmern feine Detailtexturen (Boden, Fels) bei jeder Kamerabewegung wie Moiré. Nach dem Umstellen `--import` laufen lassen.
- Flache Modelle, deren Oberseite genau auf dem Ursprung liegt (Kenney-Erdreihen, Beete, Teppiche), z-fighten mit dem Gelände. Ein paar Zentimeter anheben (5–7 cm); das Terrain ist zwischen den Stützpunkten nicht exakt so hoch wie `get_height()` an der Mitte. Mit Python die GLB-Grenzen (`accessors[POSITION].min/max`) prüfen.

## Innenräume: Wände ausblenden (Cutaway)
- Nicht nach Abstand („Wandmitte liegt > 0,4 m kameraseitig“) entscheiden – Seitenwände wechseln dann ständig, während die Figur daran entlangläuft. Stattdessen pro Wand ihre Normale nehmen (Kantenrichtung h/v), zur Kamera drehen, und ausblenden, wenn sie zur Kamera zeigt und die Figur hinter der Wandebene steht. Das ändert sich nur beim Durchqueren der Wand oder Drehen der Kamera.
- Hysterese für Winkel und Abstand und eine kurze Kulanzzeit (~0,35 s) für „drinnen“ an Zellgrenzen/Türen; Dächer jedes Bild neu nach Abstand ausblenden, nicht nur beim Betreten.

## Detailstufen und Vegetation
- `visibility_range_*_margin` ohne Überblendung ist eine Hysterese: Nach einem Ortssprung können beide Stufen unsichtbar sein. Dann Rand weglassen.
- Die Stufe schaltet nach dem Abstand zur Mitte der Kachel (MultiMesh). Kacheln müssen klein gegenüber der Schaltentfernung sein.
- Baum-GLBs mit `generate_lods=false` importieren, sonst verschwinden ferne Kronen.
- Laubkarten mit Alpha-Scissor: Mipmaps dünnen sie aus. Alpha mit der Mipstufe anheben und hochkant stehende Karten ausblenden.

## Allgemein
- Werte, die ein anderes System im selben Frame setzt (Sonnenrichtung, Himmelparameter), erst nach `await` von 1–2 Frames abfragen.
- Nach jedem neuen Shader/Effekt: `--profile` vorher/nachher.
