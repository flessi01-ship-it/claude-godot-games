---
name: godot-games
description: Arbeitsweise für eigene 3D-Spiele und begehbare 3D-Welten mit Godot 4 (GDScript oder C#/Mono) auf Windows – vom Projektaufbau über automatisierte Screenshot-Tests, Low-Poly-Modelle aus Blender-Python-Generatoren, Shader- und Kamera-Fallen und Landschaften aus echten Geodaten bis zum Windows-Export. Verwende diesen Skill immer, wenn der Nutzer an einem Godot-Spiel arbeitet oder eins anfangen will („Godot“, „GDScript“, „.tscn“, „mein Spiel“, „neue Phase“, „Feature einbauen“, „Modelle in Blender aufhübschen“, „Build exportieren“, „exe bauen“, „neue Exe“, „Himmel/Wolken/Tageszeit“, „Gelände aus Geodaten“), auch wenn er Godot nicht ausdrücklich nennt, aber in einem Projekt mit project.godot arbeitet.
---

# Godot-Spiele bauen und prüfen

Dieser Skill fasst zusammen, was sich beim Bau eines kompletten 3D-Spiels (gemütliches Insel-Spiel, Godot 4.7, isometrische Kamera) bewährt hat, ergänzt um ein großes C#-Projekt mit echten Landschaften (Geodaten, Ego-Perspektive). Der Kern: **Du kannst das Spiel nicht spielen – also lass es sich selbst vorführen.** Jede Änderung wird über Kommandozeilen-Tests gestartet, die Screenshots speichern, und du schaust dir die Bilder selbst an, bevor du „fertig“ sagst. Logs ohne Fehler beweisen fast nichts über ein Spiel; ein blasser Baum, eine doppelte Sonne oder ein schwebendes Bein steht in keinem Log.

## Grundregeln im Umgang mit dem Nutzer

- Antworte in der Sprache des Nutzers; Doku und UI-Texte ebenfalls in seiner Sprache, sofern er nichts anderes sagt.
- **Echte Spielstände nie anfassen.** Jeder Testlauf bekommt einen eigenen, absoluten Speicherordner (`--save-dir=<projekt>/test_output/<test>`). Echte Saves liegen unter `%APPDATA%\Godot\app_userdata\<Projekt>\saves` – lesen nur, wenn der Nutzer es will.
- Eigene Spiele bauen, keine Nachbauten bestehender Spiele (Namen, Figuren, Look).
- Arbeit in **Phasen**: Jede Phase endet mit Tests, Screenshots, aktualisierter Doku (`documentation/PROJECT_STATUS.md` = was fertig ist, für Menschen; `documentation/ARCHITECTURE.md` = wie es gebaut ist, für Entwickler, inkl. Testbefehle) und, wenn der Nutzer zustimmt, einem Commit.
- Fertige Ergebnisse dem Nutzer als Screenshots zeigen (Datei senden), nicht nur beschreiben.
- **Einfach und integriert.** Der Nutzer will losspielen, nicht einstellen: direkt im zuletzt besuchten Spielstand oder Gebiet starten, an einem Ort, der sofort gut aussieht. Häufig Gebrauchtes bekommt **eine** Taste mit weichem Übergang und kurzer Einblendung (z. B. T = nächste Tageszeit). Regler in den Optionen sind die Ergänzung, nicht der Hauptweg. Musst du dem Nutzer mehr als einen Schritt erklären, ist die Bedienung noch nicht fertig.
- **Committen, Hochladen, große Downloads** nur nach den Regeln des Nutzers; im Zweifel vorher fragen.
- Läuft ein Test absichtlich lange oder steht sein Fenster still, das vorher ansagen. Sonst hält der Nutzer ihn für abgestürzt und schließt ihn.

## Projektaufbau (bewährt)

Arbeitest du mit C# (`.csproj` neben `project.godot`), zuerst `references/csharp-projekte.md` lesen. Für echte Orte oder große Landschaften: `references/welt-aus-geodaten.md`.

```
project.godot
scenes/world|player|ui/         Szenen
scripts/core|world|player|camera|ui|animals|building|debug/
shaders/
assets/thirdparty/<kit>/        CC0-Kits (z. B. Kenney) + Lizenz
assets/models/custom/           eigene GLBs (aus tools/blender/)
assets/audio/                   erzeugt von tools/audio/*.py
tools/blender/  tools/audio/    reproduzierbare Generatoren (Python)
documentation/                  PROJECT_STATUS.md, ARCHITECTURE.md, screenshots/
test_output/                    Testläufe – in .gitignore
export/                         Builds – in .gitignore
```

`.gitignore` mindestens: `.godot/`, `/test_output/`, `/export/`, `__pycache__/`, `*.tmp`. `.import`-Dateien neben Assets **werden** committet (Godot braucht sie für konsistente Importe).

Systeme als Autoloads (SaveManager, AudioManager, Uhr/Wetter …), Spielobjekte reden über Gruppen (`player`, `terrain`, `saveable`) statt über feste Pfade. Speichern per „Push/Pull“: jeder Knoten der Gruppe `saveable` hat `save_key` + `save_state()`, holt beim Aufbau seine Daten mit `get_pending(key)`. JSON, jede geladene Zahl/ID prüfen, über `.tmp` + Umbenennen schreiben, `.bak` behalten. Vorsicht bei prozedural erzeugten Welten, die Zustände über Index speichern (abgebaute Felsen Nr. 412): Wird eine Ebene vergrößert oder umgebaut, verschieben sich die Indizes in alten Spielständen. Dem Nutzer das als Einschränkung nennen oder eine Layout-Versionsnummer erhöhen.

## Der Test-Kreislauf (das Wichtigste)

Ein Autoload `DebugTools` liest Benutzerargumente (alles nach `--`) und tut ohne Argumente nichts. Damit wird jede Funktion zu einem skriptbaren Durchlauf mit Screenshots. Vorlage und Details: `references/test-harness.md`.

Standardaufruf (Konsolen-Exe, damit `print` ankommt):

```bash
GODOT="<Pfad zu>/Godot_v4.x-stable_win64_console.exe"   # Pfad beim Nutzer erfragen oder suchen
"$GODOT" --path . --audio-driver Dummy --quit-after 6000 -- \
  --save-dir="$PWD/test_output/feat" --start-game --feature-test \
  --shots="$PWD/test_output/feat" --quit-after=80 > test_output/feat.log 2>&1
grep -c "SCRIPT ERROR\|ERROR:" test_output/feat.log
```

- `--quit-after <Frames>` **vor** dem `--` ist der Not-Aus der Engine; `--quit-after=<Sekunden>` danach ist der eigene, saubere Ausstieg. Beide setzen, sonst hängt ein Skriptfehler den Lauf auf.
- `--start-game` überspringt das Menü (ohne bleibt der Test im Hauptmenü). Ohne Slot gibt `save_game()` dann `false` zurück – das ist erwartet.
- `--shots=DIR` ausdrücklich setzen; sonst landen Bilder nirgends oder im alten Ordner. Vor dem Ansehen Zeitstempel prüfen (`ls -la --time-style=+%H:%M`), sonst begutachtest du alte Bilder.
- **Neue `class_name`-Skripte oder neue/geänderte Assets** → erst `"$GODOT" --headless --path . --import`. Sonst ist der Klassen-Cache veraltet (Szene lädt ohne UI, ohne sichtbaren Fehler) bzw. das Spiel nutzt das alte Modell.
- Bilder wirklich ansehen (Read-Tool). Mehrere Shots zu einem Kontaktbogen zusammenfassen: `scripts/contact_sheet.py`.
- Für jede neue Funktion einen eigenen Schalter (`--fish-test`, `--horizon-test`, `--prop-review=art+art` …) anlegen und in `ARCHITECTURE.md` unter „Testen“ dokumentieren. Ein guter Test stellt Uhrzeit/Wetter/Kamera fest ein, teleportiert die Figur an den Ort, wartet kurz (`await _wait(0.3)` – Werte werden oft erst im nächsten Frame aktualisiert) und fotografiert mit sprechendem Namen.
- Leistung: `--profile` gibt FPS/Draw Calls je Sekunde aus. Vorher/Nachher **direkt nacheinander** messen: Nach vielen Läufen taktet die Grafikkarte herunter, Werte von vorhin sind nicht vergleichbar. Ein Einbruch von wenigen Prozent nach einem Shader ist ein Hinweis, Parameter-Updates zu drosseln.
- Abschluss jeder Phase: Regression aus den wichtigsten bestehenden Tests + Profil laufen lassen, Fehler zählen, Shots kurz ansehen.
- **Vorhandene Testszenarien wiederverwenden.** Bevor du für einen Test eine Szene selbst aufbaust (Haus, Lager, Höhle), suche nach einem bestehenden Durchlauf, der das schon tut (`grep -n "func _run_.*_test" debug_tools.gd`), und rufe ihn mit `await` auf. Ein eigener Nachbau scheitert leicht (Bauplatz nicht gefunden) und weicht vom echten Spiel ab.
- **Den Fall so testen, wie der Nutzer ihn erlebt.** Geht es um „Stationen nutzen die Kiste im Haus“, gehören alle Stationen neben das echte Haus mit Kiste ins Bild – nicht eine einzelne Station irgendwo. Zeige pro Behauptung einen Screenshot, der sie belegt.
- **Bugberichte aus Spielersicht erst im Code nachprüfen.** „X sollte respawnen“ heißt oft, dass X schon respawnt, aber unbemerkt (z. B. zufällig über die ganze Insel). Dann nicht noch einmal neu bauen, sondern das Verhalten spürbar machen und dem Nutzer erklären, was schon da war.

- **Auch kaputte Eingaben testen.** Unlesbares Bild, fehlendes Feld in einer JSON-Datei, stummer Server (lokaler Socket, der annimmt und nie antwortet), leerer Datenordner. Erwartung: Nur das defekte Teil fällt weg, der Rest läuft.
- **Bedienung mit echten Eingabeereignissen prüfen** (`Input.parse_input_event`), nicht nur die Funktion dahinter aufrufen: Klick auf den Regler, Tastendruck, Esc mitten im Übergang.
- **Persönliche Einstellungen schützen.** Im Testmodus weder lesen noch schreiben. Den echten Start (ohne Testargumente) mit umgebogenem `APPDATA` prüfen, dann landet `user://` in einem Wegwerfordner.

## Eigene Low-Poly-Modelle mit Blender

Modelle entstehen aus **Python-Generatoren** (`tools/blender/<bereich>/*.py`), nie aus Handarbeit in einer .blend – so sind sie reproduzierbar und korrigierbar. Aufruf:

```bash
"<Pfad zu>/blender.exe" -b --python tools/blender/x/gen.py -- <args>
```

Baukasten für Teile mit Pivots und GLB-Export: `scripts/lowpoly_parts.py` (in das Projekt kopieren). Vorschau ohne Spiel: `scripts/preview_glb.py` rendert GLBs mit automatisch gerahmter Kamera. Alle Fallen und Muster (Farbraum, Achsen, animierte Teile, Accessoires an Knochen, Fallback): `references/blender-models.md`. Die zwei teuersten Fehler vorab:

1. **Farben linear speichern.** Blender/glTF erwarten lineare Werte. Wer HSV/sRGB-Werte direkt einträgt, bekommt im Spiel blasse, fast weißliche Farben. Immer über `lin()` umrechnen.
2. **Im Spiel prüfen, nicht nur in Blender.** Licht, Nebel, Material-Nachbearbeitung und Maßstab ändern alles. Erst ein Screenshot im Spiel neben bestehenden Assets entscheidet.

## Unteragenten orchestrieren (wenn der Nutzer es wünscht)

Bewährt: je ein günstigeres Modell (z. B. Sonnet) pro Bereich – Landschaft, Tiere, Charakter –, du bist Orchestrator. Jeder Brief enthält: Dateien/Ordner, die er anfassen darf (keine Überschneidung), Generator-Pfad, Zielordner, Maßstab und Stil der vorhandenen Assets, den Testbefehl mit eigenem `--save-dir`/`--shots`, „nicht committen“. Danach **jedes Ergebnis selbst im Spiel ansehen** und konkret nachsteuern („Kronen zu blass neben den Palmen, siehe sheet.png“). Agentenberichte sind Behauptungen, keine Belege. Commit macht der Orchestrator, nach Regressionstest.

## Rendering- und Kamera-Fallen

Gesammelte Erfahrungen zu transparenten Overlays, Sky-Shadern, Perspektiv-/Ortho-Wechsel, Nebel und Partikeln: `references/rendering-gotchas.md`. Lesen, bevor du Shader, Himmel, Nebel oder Kamera änderst.

## Windows-Export

```bash
"$GODOT" --headless --path . --export-release "Windows Desktop" export/Spiel.exe
```

Voraussetzung: Export-Vorlagen installiert, Preset in `export_presets.cfg` (Name prüfen: `grep '^name=' export_presets.cfg`). Den Aufruf mit `timeout` absichern: Er kann nach dem Schreiben der Exe hängen bleiben. Danach die **exportierte** Exe einmal mit Testargumenten starten (eigenes `--save-dir`, ein kurzer Review-Test, Screenshot ansehen) – erst dann dem Nutzer „fertig“ melden, mit Pfad und Größe. Neben die Exe gehört eine kurze `LIESMICH.txt` (Steuerung, Speicherort).

## Assets und Audio

- CC0-Kits (z. B. Kenney) passen gut; ihre Materialien zur Laufzeit vereinheitlichen (Kenney: `metallic` aus, Grün in den Spielstil verschieben) – zentral in einem `MaterialStyler`, nicht pro Modell.
- Musik/Geräusche als Python-Generatoren (`tools/audio/*.py`, z. B. Chiptune), Ausgabe WAV. Nur gezielt neu rendern; versehentlich überschriebene Dateien mit `git checkout` zurückholen.
