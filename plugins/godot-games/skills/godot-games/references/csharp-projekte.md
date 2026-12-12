# Godot mit C# (.NET/Mono)

Lohnt sich bei viel Rechenarbeit (Geländeanalyse, große Netze, Dateiformate, Downloads) oder wenn Code mit einem anderen .NET-Programm geteilt wird. Für kleine Spiele bleibt GDScript einfacher.

## Aufbau
- Es braucht die **Mono-Fassung** der Engine, die passenden Mono-Exportvorlagen und das .NET-SDK.
- `.sln` und `.csproj` gehören ins Projekt und ins Git. Ohne `.sln` entsteht beim Export eine Exe, die sofort abstürzt.
- Gemeinsamen Code aus einem Nachbarprojekt per `<Compile Include="..\x.cs" Link="…" />` einbinden statt kopieren.
- Neben der Exe liegt ein Ordner `data_<Projekt>_windows_x86_64`. Weitergegeben wird immer der ganze Exportordner.
- Daten, die nicht ins Paket gehören (Karten, eigene Fotos), liegen neben der Exe. Ordner in der Exe über `OS.GetExecutablePath()`, im Editor (`OS.HasFeature("editor")`) über `ProjectSettings.GlobalizePath("res://")` bestimmen.

## Testen
Erst bauen, dann starten; sonst läuft unbemerkt die alte DLL:

```bash
dotnet build -v q --nologo 2>&1 | grep -E 'error|warning' | sort -u
[ "${PIPESTATUS[0]}" = 0 ] || exit 1
timeout ${ZEIT:-200} "$GODOT" --path . --audio-driver Dummy --resolution 1600x900 -- "$@" > "$AUS/log.txt" 2>&1
```

- Selbsttest als Knoten, der nur bei Testargumenten angelegt wird. Alles in `try/catch`, Fehler ausgeben, immer mit `GetTree().Quit()` enden.
- `async void _Ready` nur dort, wo jede Ausnahme gefangen wird: Nicht gefangene Ausnahmen verschwinden sonst im Log.
- Kommazahlen aus Argumenten und Dateien mit `CultureInfo.InvariantCulture` lesen. Auf deutschem Windows wird aus `1.5` sonst 15.
- Schwere Rechnungen mit `Task.Run`, aber Knoten, Texturen und Materialien nur im Hauptthread anfassen.

## Export
- `--headless --export-release` kann **nach** dem Schreiben der Exe hängen bleiben. Mit `timeout` starten, danach Zeitstempel der Exe prüfen und sie einmal laufen lassen.
- Vorher prüfen, ob das Spiel beim Nutzer läuft; dann ist die Exe gesperrt. Nicht beenden, sondern Bescheid sagen.
- Meldungen `BUG: Unreferenced static string` nach einem Abbruch durch `timeout` sind Aufräumlärm, kein Fehler im Spiel.
