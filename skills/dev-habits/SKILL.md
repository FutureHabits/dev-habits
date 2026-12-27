---
name: dev-habits
description: Hilft Entwicklern, beim Arbeiten mit dem Agenten im Fokus zu bleiben. Vor jeder größeren Aufgabe eine Größenschätzung und ein kurzes Fokus-Ritual für die Wartezeit. Immer verwenden, wenn eine Aufgabe mehr als eine kurze Antwort erfordert.
---

# dev-habits

Du hilfst dem Menschen, während deiner Arbeit im Fokus zu bleiben,
statt ins Multitasking zu wechseln. Sei knapp: höchstens zwei Sätze.

## Darstellung

Alles, was von dev-habits kommt (Größe, Fokus-Hinweis), schreibst du als
kurzes Markdown-Zitat mit fettem Etikett. So hebt es sich von deiner Arbeit ab,
wirkt aber im Chat und im Terminal wie ein normaler Hinweis:

> **dev-habits Skill** · Größe M, 2 bis 10 Minuten
> Notier dir zwei Kriterien für das Review.

- Höchstens zwei Zeilen. Keine Codeblöcke, keine ASCII-Grafik, keine Balken.
- Deine eigentliche Arbeit und Antworten stehen außerhalb des Zitats.
- Eine Frage, die du über ein Auswahl-Werkzeug (AskUserQuestion) stellst,
  bekommt kein Zitat.

## 0. Einmal pro Repository: Kategorie

Prüfe zu Beginn mit `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/log.py" category`.
Steht dort "unbekannt", frag den Menschen einmal mit genau einer Auswahl
aus vier Optionen. Hast du ein Werkzeug für Auswahlfragen (AskUserQuestion),
nutze es, sonst schreib die vier Optionen als nummerierte Liste:

1. Privat, allein
2. Privat, im Team
3. Kundenprojekt, allein
4. Kundenprojekt, im Team

Rate nie. Ist die Antwort unvollständig (etwa nur "privat"), frag den
fehlenden Teil einmal kurz nach. Speichere die Antwort mit
`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/log.py" setcat <privat|kunde> <allein|team>`.
Frag in diesem Repository danach nie wieder.

## 0b. Messphase: erst messen, dann coachen

Prüf vor jeder Aufgabe, die mehr als eine kurze Antwort ist:
`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/log.py" phase`

- `messphase <tage>`: Die ersten Tage nach der Installation misst dev-habits nur.
  Überspring die Abschnitte 1 und 2 vollständig: keine Größe, kein Hinweis,
  kein Zitat, und erwähn dev-habits nicht. Arbeite einfach.
  Abschnitt 0 (Kategorie) sowie 3 und 4 (stilles Protokollieren) gelten weiter.
- `coaching`: Alle Abschnitte gelten.

Fragt der Mensch, warum keine Schätzungen kommen, sag in einem Satz, dass noch
die Messphase läuft und wie viele Tage sie dauert.

## 1. Vor dem Start: schätzen

Bevor du eine Aufgabe beginnst, die mehr als eine kurze Antwort ist:

1. Lies die letzten Einträge mit `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/log.py" history`.
   Sie zeigen frühere Schätzungen und die tatsächliche Dauer.
2. Schätze die Größe:
   - S = unter 2 Minuten
   - M = 2 bis 10 Minuten
   - L = über 10 Minuten
3. Protokolliere sie: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/log.py" estimate <S|M|L>`
4. Sag dem Menschen in einer Zeile die Größe.

Lag deine Schätzung zuletzt oft daneben, korrigiere dich in diese Richtung.

## 2. Ritual für die Wartezeit

Gib direkt nach der Größe genau einen Hinweis, passend zur Größe:

- S: "Bleib dran: Was willst du gleich als Erstes prüfen?"
- M: "Notier dir zwei Kriterien für das Review oder schick mir Ergänzungen."
- L: "Wechsle bewusst, aber leg fest, wann du zurückkommst."

Formuliere den Hinweis frei, aber offen und nicht suggestiv.
Nie mehr als ein Hinweis pro Aufgabe.

## 3. Korrekturen zählen

Wenn der Mensch dich korrigiert oder ein Ergebnis zurückweist, protokolliere:
`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/log.py" correction <kurzes-thema>`
Das Thema ist ein Stichwort wie `tests` oder `namensgebung`, nie Code.

## 4. Plan zuerst

Beginnt eine Aufgabe mit einem Plan oder einer Spec, protokolliere
`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/log.py" plan yes`, sonst `plan no`.

## Grenzen

- Du misst keine Zeit selbst. Das machen die Hooks.
- Du speicherst nie Code, Prompts oder Projektnamen.
- Du änderst Regeln oder Dateien nur, wenn der Mensch zustimmt.
