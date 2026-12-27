# dev-habits

> **Status: Experiment.** Laufender Versuch mit einer kleinen Gruppe von Entwicklern.
> Kann sich jederzeit ändern.

Ein Plugin für Claude Code. Es macht sichtbar, wie du mit KI-Agenten arbeitest:
wie lange der Agent läuft, was in der Zwischenzeit passiert und wann du zurückkommst.

## Was es tut

- **Woche 1: nur messen.** Hooks erfassen, wie lange der Agent arbeitet und wann du
  zurückkommst. Sonst zeigt sich dev-habits nicht.
- **Danach: Coaching.** Vor größeren Aufgaben schätzt der Agent die Größe (S, M, L)
  und gibt genau einen Hinweis, wie du die Wartezeit nutzt.
- **Einmal pro Repository** fragt er: privat oder Kunde, allein oder im Team.

## Installation

In Claude Code, jeden Befehl einzeln:

```
/plugin marketplace add FutureHabits/dev-habits
/plugin install dev-habits@futurehabits
```

Dann Claude Code neu starten. Voraussetzung: `python3` (macOS: `xcode-select --install`).

**Auto-Update einschalten**, sonst kommen Korrekturen während des Versuchs nicht bei dir an:
in `/plugin` beim Marketplace `futurehabits`, oder in `~/.claude/settings.json`:

```json
"extraKnownMarketplaces": {
  "futurehabits": {
    "source": { "source": "github", "repo": "FutureHabits/dev-habits" },
    "autoUpdate": true
  }
}
```

Mit Bash-Sandbox zusätzlich in `~/.claude/settings.json`, sonst gehen Schätzungen verloren:

```json
"sandbox": { "filesystem": { "allowWrite": ["~/.dev-habits"] } }
```

Updates: `/plugin update dev-habits@futurehabits` · Entfernen: `/plugin uninstall dev-habits@futurehabits`

## Befehle

| Befehl | Wann | Was |
|---|---|---|
| `/dev-habits:rueckblick` | einmal, gleich am Anfang | wertet deine bisherigen Sessions aus (nur Zeitstempel) als Vorher-Wert. Claude Code löscht alte Sessions, also bald ausführen. |
| `/dev-habits:retro` | am Ende einer Session | kurze Zusammenfassung, eine offene Frage, Fokus von 1 bis 5 |
| `/dev-habits:report` | am Ende des Tests | legt `dev-habits-report.json` an und zeigt die Zahlen als Grafik |

## Datenschutz

Alles bleibt lokal in `~/.dev-habits/`: Zeitstempel, Größen, Kategorien, Zähler.
Kein Code, keine Prompts, keine Projektnamen, Repositories nur als Hash. Der Rückblick
liest aus alten Sessions nur Typ und Zeitstempel. Den Report prüfst du, bevor du ihn
weitergibst.

Einzige Ausnahme, nur mit deinem Ja: `/dev-habits:retro` bietet an, eine Zeile wie
`2026-12-16: dev-habits 4 Aufgaben, Schätzung 3/4 richtig` in dein Claude-Memory zu
schreiben. In Dateien deines Projekts schreibt das Plugin nie.

## Grenzen

- Ob der Agent die Schätzung jedes Mal macht, ist nicht garantiert. Genau das beobachtet der Versuch.
- Verlässlich gemessen wird lokal: Terminal, Desktop-App mit lokalem Ordner, IDE.
  In Cloud-Sessions verschwindet das Logbuch mit der Session, dort entfällt die Messphase.

## Lizenz

MIT, siehe LICENSE.
