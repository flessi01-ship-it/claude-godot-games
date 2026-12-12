# godot-games – Claude-Code-Plugin

Ein Skill für Claude Code, der eine erprobte Arbeitsweise für eigene 3D-Spiele mit **Godot 4** (GDScript oder C#, Windows) mitbringt:

- **Automatisierte Screenshot-Tests:** Ein `DebugTools`-Autoload macht jede Funktion per Kommandozeile abspielbar. Claude prüft die Bilder selbst, statt sich auf Logs zu verlassen.
- **Low-Poly-Modelle aus Blender-Python-Generatoren:** reproduzierbar, mit Baukasten für animierbare Teile (`lowpoly_parts.py`), Vorschau-Renderer und den typischen Fallen (Farbraum, Achsen, Maßstab).
- **Rendering- und Kamera-Fallen:** Sky-Shader, transparente Overlays, Wechsel zwischen Ortho- und Perspektivkamera, Nebel.
- **Himmel und Tageszeiten**, Detailstufen, Vegetation: gemessene Kosten und typische Fehler.
- **C#/Mono-Projekte** und **echte Orte aus offenen Geodaten** mit Lizenznachweis.
- **Phasenweises Arbeiten** mit Doku (`PROJECT_STATUS.md`, `ARCHITECTURE.md`), Regressionstests und Windows-Export.
- Optional: **Unteragenten** für Landschaft, Tiere und Charakter orchestrieren.

Der Skill ist auf Deutsch geschrieben; Claude antwortet trotzdem in der Sprache des Nutzers.

## Installation

In Claude Code:

```
/plugin marketplace add flessi01-ship-it/claude-godot-games
/plugin install godot-games@godot-games
```

Oder ohne Marketplace: den Ordner `plugins/godot-games/skills/godot-games` nach `~/.claude/skills/` kopieren.

## Voraussetzungen

- Godot 4.x (Konsolen-Exe für Tests), optional Export-Vorlagen
- Optional Blender 4.x/5.x für Modelle, Python 3 mit Pillow für Kontaktbögen

## Inhalt

```
plugins/godot-games/skills/godot-games/
  SKILL.md                         Arbeitsweise (wird bei Godot-Arbeit geladen)
  references/test-harness.md       Vorlage DebugTools-Autoload, Testmuster
  references/blender-models.md     Blender → GLB → Godot, animierte Teile, Accessoires
  references/rendering-gotchas.md  Shader-, Himmel-, Nebel- und Kamera-Fallen
  references/csharp-projekte.md    Aufbau, Tests und Export mit C#
  references/welt-aus-geodaten.md  Gelände, Häuser, Fotos, Downloads, Lizenzen
  scripts/lowpoly_parts.py         Blender-Baukasten (Teile mit Pivot, GLB-Export)
  scripts/preview_glb.py           GLBs nebeneinander rendern (auto-gerahmt)
  scripts/contact_sheet.py         Screenshots zu einem Kontaktbogen
```

## Lizenz

MIT
