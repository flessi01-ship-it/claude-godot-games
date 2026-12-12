# Test-Harness: `DebugTools`-Autoload

Ziel: Jede Funktion des Spiels lässt sich ohne Menschen durchspielen und fotografieren. Ein Autoload (in `project.godot` als `DebugTools` eintragen) liest die Benutzerargumente und ist ohne Argumente komplett inaktiv – er kann also auch im Export bleiben.

## Gerüst

```gdscript
extends Node
## Development helpers, controlled by command-line user arguments (after `--`).
##   --start-game  --shots=DIR  --shot-times=2,5  --quit-after=10  --profile
##   --save-dir=DIR (never touch real saves)  --hour=21.5  --weather=storm
##   --<feature>-test ...

var _args := {}
var _time := 0.0
var _shot_dir := ""
var _shot_index := 0
var _quit_after := -1.0

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS   # läuft auch bei Pause weiter
	for a in OS.get_cmdline_user_args():
		var parts := a.trim_prefix("--").split("=", true, 1)
		_args[parts[0]] = parts[1] if parts.size() > 1 else "true"
	if _args.is_empty():
		set_process(false)
		return
	_shot_dir = _args.get("shots", "")
	if _shot_dir != "":
		DirAccess.make_dir_recursive_absolute(_shot_dir)
	_quit_after = float(_args.get("quit-after", "-1"))
	# save-dir muss VOR dem ersten Zugriff des SaveManagers gesetzt werden
	# (SaveManager liest es selbst aus den Argumenten oder bekommt es hier).
	if _args.has("start-game"):
		_start_game.call_deferred()
	if _args.has("feature-test"):
		_run_feature_test.call_deferred()

func _process(delta: float) -> void:
	_time += delta
	if _quit_after > 0.0 and _time >= _quit_after:
		get_tree().quit()

func _capture(name := "") -> void:
	if _shot_dir == "":
		return
	var img := get_viewport().get_texture().get_image()
	var file := ("%s.png" % name) if name != "" else ("shot_%02d.png" % _shot_index)
	img.save_png(_shot_dir.path_join(file))
	print("[debug] screenshot ", file)
	_shot_index += 1

func _wait(t: float) -> void:
	await get_tree().create_timer(t).timeout
```

## Muster für einen Funktionstest

```gdscript
func _run_feature_test() -> void:
	await _wait(2.0)                         # Welt aufbauen lassen
	Clock.set_hour(11.0); Weather.force(&"sunny")
	var p := get_tree().get_first_node_in_group(&"player") as Node3D
	p.global_position = Vector3(30, 0, 70)  # an den Ort teleportieren
	_cam_rig().set_zoom(14.0)
	await _wait(0.4)                         # 1–2 Frames für Updates
	_capture("feature_overview")
	print("[feature] state=", some_system.debug_state())  # prüfbare Logzeile
	get_tree().quit()                        # nicht bis --quit-after warten
```

Regeln, die sich bewährt haben:
- Jede prüfbare Aussage als Logzeile mit Präfix (`[build] … -> OK`) – dann reicht `grep`.
- Benannte Screenshots (`animal_parrot.png`) statt nur Nummern.
- Zustände, die ein Bild braucht (Nebel aufgedeckt, Tageszeit, Wetter), im Test erzwingen – sonst testet man Zufall.
- Reviews einzelner Objekte: einen Schalter wie `--prop-review=a+b` bauen, der je Art eine platzierte Instanz sucht (Kindknoten `<art>_<n>` oder Gruppe), Nebel aufdeckt, die Figur daneben stellt, Kamera fest einstellt und `prop_<art>.png` speichert.
- Ein Not-Aus über Engine-`--quit-after <Frames>` gehört in jeden automatisierten Aufruf.
- Erkundungsnebel vor Nahaufnahmen aufdecken (`fog.reveal(pos, r)`) und die Figur kurz hinstellen – sonst zeigt das Bild nur grauen Nebel.
- Flackern lässt sich zählen statt nur fotografieren: die Figur in kleinen Schritten über einen Pfad bewegen (Position setzen, 2 Frames warten), dabei den Zustand (z. B. Menge ausgeblendeter Wände) vergleichen und Wechsel zählen; das für mehrere Kamerawinkel wiederholen. Wenige Wechsel = an echten Grenzen, Dutzende = Flackern.
- Prüfungen relativ formulieren (`vorher - 6`), nicht mit absoluten Zahlen: Ein wiederverwendetes Szenario bringt eigene Gegenstände mit (Truhe war schon voll).
- Für Wiederauftauchen/Nachwachsen nicht echt warten: `skip_time(sekunden)` des Systems aufrufen und danach Anzahl und Abstand zum alten Platz loggen.

## Typische Befehle

```bash
# Importieren nach neuen class_names / Assets
"$GODOT" --headless --path . --import
# Funktionstest
"$GODOT" --path . --audio-driver Dummy --quit-after 6000 -- --save-dir="ABS/test_output/x" --start-game --x-test --shots="ABS/test_output/x" --quit-after=80 > test_output/x.log 2>&1
# Leistung
"$GODOT" --path . --audio-driver Dummy --quit-after 6000 -- --save-dir="ABS/test_output/prof" --start-game --profile --quit-after=40 | grep profile
# Kontaktbogen
python <skill>/scripts/contact_sheet.py test_output/x/sheet.png test_output/x/*.png
```

In Git Bash Pfade mit Leerzeichen bei Umleitungen nicht über eine Variable mit Leerzeichen schreiben (`> $T/x.log` → „ambiguous redirect“); relative Pfade für Logs nutzen.
