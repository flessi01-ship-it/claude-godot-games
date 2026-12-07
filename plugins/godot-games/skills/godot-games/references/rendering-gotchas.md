# Rendering-, Shader- und Kamera-Fallen (Godot 4, Forward+)

## Transparente Overlays
- Reihenfolge transparenter Flächen über `render_priority` festlegen (z. B. Nebel 120, Dunst 121, Regenbogen 125, Sternschnuppe 126). Eine Schicht „unsichtbar“? Meist liegt sie unter einer anderen.
- Kameragebundene Effekte (Sternschnuppe, Regenbogen) als Quads im Kameraraum; im Perspektivmodus stattdessen als `top_level`-Objekte weit entfernt in der Welt, sonst verzerren sie oder kleben am Bild.
- `Basis.scaled()` skaliert global. Für „ausrichten, dann skalieren“: `Basis.looking_at(dir, up) * Basis.from_scale(s)`.

## Himmel (Sky-Shader)
- Sonnen-/Mondscheiben über die Sehnenlänge `length(d - dir)` zeichnen, nicht über `dot(d, dir)` nahe 1 – Präzisionsverlust ergibt Vielecke.
- `AT_CUBEMAP_PASS` nur den Verlauf zeichnen lassen (Licht/Reflexe), Details nur im Hauptpass.
- Jede Parameteränderung rendert die Sky-Radiance neu: Updates drosseln (z. B. nur alle 2 s, jedes Bild nur, wenn der Himmel sichtbar ist), `radiance_size` klein halten.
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

## Allgemein
- Werte, die ein anderes System im selben Frame setzt (Sonnenrichtung, Himmelparameter), erst nach `await` von 1–2 Frames abfragen.
- Nach jedem neuen Shader/Effekt: `--profile` vorher/nachher.
