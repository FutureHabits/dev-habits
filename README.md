# dev-habits

> **Status: Experiment, Version 0, ungetestet.**
> Dieses Repo gehört zu einem laufenden Versuch mit einer kleinen Gruppe von Entwicklern.
> Es kann sich jederzeit ändern und ist noch nicht für den produktiven Einsatz gedacht.

Ein Plugin für Claude Code, das beim Arbeiten mit KI-Agenten im Fokus hält.

## Wozu

dev-habits macht sichtbar, wie du mit KI-Agenten arbeitest: wie lange der Agent
läuft, was in der Zwischenzeit passiert und wann du zurückkommst.

## Was es tut

- **Vor jeder größeren Aufgabe** schätzt der Agent die Größe (S, M, L) und gibt
  genau einen Hinweis, wie du die Wartezeit nutzt, statt ins Multitasking zu springen.
- **Einmal pro Repository** fragt er, ob es ein privates oder ein Kundenprojekt ist
  und ob du allein oder im Team arbeitest.
- **Hooks** messen deterministisch, wie lange der Agent arbeitet und wie lange es
  dauert, bis du wieder reagierst.
- **/dev-habits:retro** am Ende einer Session: kurze Zusammenfassung, höchstens eine
  vorgeschlagene Regel, eine offene Frage, eine Fokusfrage von 1 bis 5 und, wenn du
  zustimmst, eine Zusammenfassungszeile in deinem Claude-Memory.

## Rückblick: alte Sessions auswerten

```
/dev-habits:rueckblick
```

Wertet deine bisherigen Claude-Code-Sessions aus `~/.claude/projects/` lokal aus,
und zwar nur die Zeit vor der Installation von dev-habits. Gelesen werden nur
Nachrichtentyp und Zeitstempel, keine Inhalte. Ergebnis: Zahl der Agenten-Runden,
Dauer der Runden (Streuung, nicht nur Median), deine Rückkehrzeiten als Verteilung
und wie oft du während der Arbeit des Agenten dazwischengetippt hast.

Das ist eine Ausgangsmessung aus einer Zeit, in der niemand wusste, dass gemessen
wird. Claude Code löscht alte Sessions nach einer Weile, also lieber bald ausführen.
Das Ergebnis erscheint im Report unter `rueckblick`.

## Gamification Mode (optional, standardmäßig aus)

```
/dev-habits:gamification-mode on
```

Bei Aufgaben der Größe M oder L ersetzt ein kurzes Spiel den Fokus-Hinweis.
Während der Agent arbeitet, beantwortest du eine Frage zur Aufgabe, am Ende
wird geprüft. Welches Spiel dran ist, bestimmt das Skript reihum:

| Spiel | Frage | Geprüft | braucht Git |
|---|---|---|---|
| Vorhersage | Welche Dateien werden geändert? | gegen `git status`, deterministisch | ja |
| Risiko | Wo könnte es brechen? | deckt ein Test die Stelle ab? | ja |
| Randfall | Welcher Sonderfall fehlt? | wird er jetzt behandelt? | nein |
| Kriterien | Zwei Kriterien vorab | erfüllt oder nicht | nein |
| Erklären | Wie würdest du es lösen? | Vergleich mit dem Weg des Agenten | nein |

Außer bei der Vorhersage urteilt der Agent selbst, muss jedes Urteil aber mit
einem Beleg (Test, Datei mit Zeile) begründen. Der Report weist das je Spiel
als `pruefung: urteil` aus. Keine Punkte, keine Ranglisten, keine Serien.
"Pause" ist immer eine gültige Antwort. Gespeichert werden nur Zahlen
(Treffer, Gesamt), keine Dateinamen und keine Antworten.

Der Report trennt alle Kennzahlen nach `ohne_spiel` und `mit_spiel`. So lässt
sich vergleichen, ob das Spiel etwas verändert, etwa zwei Wochen ohne und zwei
Wochen mit eingeschaltetem Modus.

Ausschalten: `/dev-habits:gamification-mode off`

## Installation

In Claude Code, **jeden Befehl einzeln** eingeben und mit Enter bestätigen:

1. Marketplace hinzufügen:

   ```
   /plugin marketplace add FutureHabits/dev-habits
   ```

2. Plugin installieren (entfällt, wenn du es im Dialog nach Schritt 1 schon installiert hast):

   ```
   /plugin install dev-habits@futurehabits
   ```

3. Claude Code neu starten.

Beim ersten Start nach der Installation zeigt dev-habits einmal eine kurze Begrüßung:
was es tut, wo die Daten liegen und welche Befehle es gibt. Nach einem Update
erscheint einmal ein Hinweis auf die neue Version.
In Cloud-Sessions erscheint keine Begrüßung.

Prüfen: `/dev-habits:` eintippen. Werden `retro` und `report` vorgeschlagen, ist das Plugin aktiv.

Oder im Terminal:

```bash
claude plugin marketplace add FutureHabits/dev-habits
claude plugin install dev-habits@futurehabits
```

Danach Claude Code neu starten. Deine `settings.json` wird nicht verändert.

Updates: `/plugin update dev-habits@futurehabits`
Entfernen: `/plugin uninstall dev-habits@futurehabits`

Voraussetzung: `python3` muss installiert sein (auf macOS über `xcode-select --install`).

Läuft Claude Code mit Bash-Sandbox, darf der Agent nicht nach `~/.dev-habits` schreiben,
und Schätzungen gehen verloren. Abhilfe in `~/.claude/settings.json`:

```json
"sandbox": {
  "filesystem": { "allowWrite": ["~/.dev-habits"] }
}
```

## Datenschutz

Das Logbuch liegt nur bei dir in `~/.dev-habits/log.jsonl`. Es enthält Zeitstempel,
Größen, Kategorien und Zähler. Kein Code, keine Prompts, keine Projektnamen.
Repositories werden nur als Hash gespeichert. Das Logbuch bleibt erhalten, wenn du
das Plugin entfernst.

**Ausnahme, nur mit deiner Zustimmung:** Hat deine Claude-Umgebung ein Memory,
bietet `/dev-habits:retro` am Ende an, eine einzige Zusammenfassungszeile dort
zu speichern, zum Beispiel `2026-12-16: dev-habits 4 Aufgaben, Schätzung 3/4 richtig, privat`.
Du siehst die Zeile vorher wörtlich und entscheidest jedes Mal neu. Ohne dein Ja
wird nichts gespeichert. In Dateien deines Projekts schreibt das Plugin nie.

## Report

Am Ende des Tests in Claude Code:

```
/dev-habits:report
```

Das legt `dev-habits-report.json` im aktuellen Verzeichnis an und zeigt dir den Inhalt.
Schau dir die Datei an, bevor du sie weitergibst. Sie enthält nur Kennzahlen.

## Lizenz

MIT, siehe LICENSE.

## Bekannte Grenzen

- Ob der Agent die Schätzung wirklich jedes Mal aufruft, ist nicht garantiert.
  Genau das wird im Versuch beobachtet.
- Gemessen wird verlässlich in Claude Code im Terminal und im Code-Tab der
  Desktop-App. In Cloud-Sessions laufen die Hooks auch, schreiben aber in ein
  Logbuch, das mit der Session wieder verschwindet. Andere Oberflächen sind
  noch nicht getestet.
