# Low-Poly-Modelle mit Blender-Python für Godot

## Pipeline

1. Generator in `tools/blender/<bereich>/gen_x.py`, gemeinsamer Baukasten `tools/blender/lowpoly_parts.py` (Kopie von `scripts/lowpoly_parts.py` aus diesem Skill).
2. `blender -b --python gen_x.py -- <ausgabe>` → GLB nach `assets/models/custom/<bereich>/`.
3. Schnellblick ohne Spiel: `blender -b --python <skill>/scripts/preview_glb.py -- out.png a.glb b.glb` (Kamera rahmt automatisch, nebeneinander).
4. `godot --headless --path . --import`, dann **im Spiel** fotografieren (Review-Test) – neben vorhandenen Assets, bei Spiel-Kamera und -Licht.
5. Generator + GLB + `.glb.import` committen, `__pycache__` ignorieren.

## Fallen

- **Farbraum:** `Base Color` in Blender und `baseColorFactor` im glTF sind *linear*. Eingegebene HSV-/sRGB-Werte erst umrechnen (`lin()`), sonst erscheinen sie im Spiel deutlich heller und entsättigt. Prüfen: GLB-JSON lesen (`baseColorFactor` dunkler Grüntöne liegt etwa bei 0.04–0.35, nicht bei 0.5–0.8).
- **Nachbearbeitung im Spiel:** Ein Laufzeit-Styler (z. B. Farbtonverschiebung für Kenney-Grün in einem Hue-Bereich) greift auch auf eigene Modelle. Entweder eigene Farben bewusst außerhalb des Bereichs wählen oder eigene Modelle vom Styler ausnehmen – und das dokumentieren.
- **Achsen:** Godot ist Y-oben, Blender Z-oben. Der glTF-Exporter (`export_yup=True`) dreht um. Im Baukasten in Godot-Koordinaten denken und mit `g2b(v) = (x, -z, y)` nach Blender übertragen.
- **Maßstab:** Vor dem Bauen die Höhe vergleichbarer bestehender Assets nachsehen (Kenney-Busch ≈ 0,35 m, im Spiel ×4,5–6 skaliert). Skalierung in der Prop-Tabelle, nicht im Modell verstecken, wenn Varianten gewünscht sind.
- **Flat Shading** (`f.smooth = False`) und wenige Segmente (5–9) halten den Low-Poly-Look und die Dreieckszahl klein (Bäume ~300–800 Tris, Tiere ~300–1200).
- **Doppelseitig** exportieren, wenn Kronen/Blätter dünn sind; sonst Löcher von hinten.
- Vorschau-Kamera an der Bounding Box ausrichten; feste Kameras zeigen bei kleinen Tieren (0,3 m) nur Grau.

## Animierte Teile (Tiere)

- Ein Mesh-Objekt pro beweglichem Teil (`body`, `wing_l`, `tail`, `leg_0` …). **Objekt-Ursprung = Gelenk (Pivot).**
- In Godot die Teile lesen statt die Szene zu instanziieren:

```gdscript
static func glb_parts(path: String) -> Dictionary:
	var out := {}
	var ps := load(path) as PackedScene
	if ps == null:
		return out
	var root := ps.instantiate()
	for c in root.get_children():
		if c is MeshInstance3D:
			out[String(c.name)] = {"mesh": c.mesh, "pos": c.position}
	root.free()
	return out
```

  Pro Teil einen `Node3D`-Pivot an `pos` anlegen, Mesh darunter; die Animation dreht nur Pivots. Fehlt das GLB → alte Primitive als Fallback bauen (Spiel bleibt lauffähig).
- Code, der Pivots zusätzlich dreht (z. B. Beine ±0,7 rad nach außen), beim Modellieren mitdenken: In der ungedrehten Blender-Vorschau sehen solche Teile falsch aus, im Spiel richtig.
- Farbvarianten (Krabbe/Einsiedlerkrebs) über Materialnamen (`body`, `leg`) im Code umfärben, statt Modelle zu duplizieren.
- Dünne Teile in Bodennähe (Beine im Flachwasser) werden von Wasser/Nebel geschluckt: etwas dicker/länger bauen und an den Körper anschließen lassen.

## Accessoires an der Spielfigur

`BoneAttachment3D` an das `Skeleton3D` der Figur hängen (`bone_name = "head"`/`"torso"`), GLB darunter instanziieren, kleine Neigung/Offset pro Teil in einer Tabelle. Größe im Spiel aus mehreren Blickwinkeln prüfen (Hut und Rucksack geraten leicht zu groß).

## Brief für einen Modell-Unteragenten (Vorlage)

> Baue/überarbeite <Modelle> als Blender-Python-Generator in `tools/blender/<bereich>/`. Ausgabe GLB nach `assets/models/custom/<bereich>/`. Stil: Low-Poly, Flat Shading, satte Farben passend zu <vorhandene Assets>, Maßstab wie <Referenz>. Farben über `lin()` linear speichern. Du darfst nur <Dateien> ändern. Prüfe im Spiel mit `<Testbefehl mit eigenem --save-dir/--shots>` und schau dir die Bilder an. Nicht committen. Berichte: geänderte Dateien, Pfade der Screenshots, offene Punkte.
