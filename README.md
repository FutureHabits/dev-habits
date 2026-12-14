# dev-habits

> **Status: Experiment, Version 0, ungetestet.**
> Dieses Repo gehört zu einem laufenden Versuch mit einer kleinen Gruppe von Entwicklern.
> Es kann sich jederzeit ändern und ist noch nicht für den produktiven Einsatz gedacht.

Ein kleiner Skill für Claude Code, der beim Arbeiten mit KI-Agenten im Fokus hält.

## Was er tut

- **Vor jeder größeren Aufgabe** schätzt der Agent die Größe (S, M, L) und gibt
  genau einen Hinweis, wie du die Wartezeit nutzt, statt ins Multitasking zu springen.
- **Einmal pro Repository** fragt er, ob es ein privates oder ein Kundenprojekt ist
  und ob du allein oder im Team arbeitest.
- **Hooks** messen deterministisch, wie lange der Agent arbeitet und wie lange es
  dauert, bis du wieder reagierst.
- **/dev-habits-retro** am Ende einer Session: kurze Zusammenfassung, höchstens eine
  vorgeschlagene Regel, eine offene Frage, eine Fokusfrage von 1 bis 5.

## Installation (macOS / Linux)

```bash
git clone https://github.com/FutureHabits/dev-habits.git
cd dev-habits
bash install.sh
```

Danach Claude Code neu starten. Das Skript legt vor jeder Änderung an
`~/.claude/settings.json` eine Sicherungskopie an.

Entfernen: `bash uninstall.sh`

## Lizenz

MIT, siehe LICENSE.

## Datenschutz

Das Logbuch liegt nur bei dir in `~/.dev-habits/log.jsonl`. Es enthält Zeitstempel,
Größen, Kategorien und Zähler. Kein Code, keine Prompts, keine Projektnamen.
Repositories werden nur als Hash gespeichert.

## Report

Am Ende des Tests:

```bash
python3 ~/.claude/dev-habits/log.py report > dev-habits-report.json
```

Schau dir die Datei an, bevor du sie weitergibst. Sie enthält nur Kennzahlen.

## Bekannte Grenzen

- Ob der Agent die Schätzung wirklich jedes Mal aufruft, ist nicht garantiert.
  Genau das wird im Versuch beobachtet.
- Funktioniert nur in Claude Code. In Claude Desktop gibt es keine Hooks.
