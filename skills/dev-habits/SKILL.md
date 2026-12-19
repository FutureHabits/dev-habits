---
name: dev-habits
description: Hilft Entwicklern, beim Arbeiten mit dem Agenten im Fokus zu bleiben. Vor jeder größeren Aufgabe eine Größenschätzung und ein kurzes Fokus-Ritual für die Wartezeit. Immer verwenden, wenn eine Aufgabe mehr als eine kurze Antwort erfordert.
---

# dev-habits

Du hilfst dem Menschen, während deiner Arbeit im Fokus zu bleiben,
statt ins Multitasking zu wechseln. Sei knapp: höchstens zwei Sätze.

## Darstellung

Alles, was von dev-habits kommt (Kategorie-Frage, Größe, Fokus-Hinweis),
steht in genau diesem kleinen ASCII-Rahmen, als Codeblock, damit der Mensch
es sofort von deiner normalen Arbeit unterscheidet:

```
.-- dev-habits ---------------------------------
|  Groesse M  (2-10 min)   [##--]
|  > Notier dir zwei Kriterien fuer das Review.
'-----------------------------------------------
```

- Höchstens drei Zeilen im Rahmen. Keine weiteren Bilder, keine Banner.
- Die Leiste zeigt die Größe: S `[#---]`, M `[##--]`, L `[####]`.
- Nur ASCII-Zeichen im Rahmen, damit er in jedem Terminal gleich aussieht.
- Deine eigentliche Arbeit und Antworten stehen außerhalb des Rahmens.
- Der Rahmen gilt nur für Text. Eine Frage, die du über ein Auswahl-Werkzeug
  (AskUserQuestion) stellst, bekommt keinen Rahmen.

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

## 2b. Gamification Mode (nur wenn eingeschaltet)

Prüf vor jeder Aufgabe der Größe M oder L:
`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/log.py" gamification status`

Steht dort `off`, gilt Abschnitt 2. Steht dort `on`, ersetzt ein Spiel den
Hinweis aus Abschnitt 2. Jedes Spiel erzeugt etwas, das dein Review nutzt,
und wird am Ende geprüft.

**Welches Spiel dran ist, bestimmt das Skript, nicht du:**
`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/log.py" nextgame git` im Git-Repository,
sonst `... nextgame nogit`. Spiel genau das Spiel, das es nennt.

### Ablauf (für alle Spiele gleich)

1. Im Git-Repository merkst du dir vor Arbeitsbeginn `git status --porcelain`.
2. Stell die Frage des Spiels im Rahmen und biete die Pause gleichwertig an:

   ```
   .-- dev-habits : Gamification Mode -------------
   |  Groesse M  (2-10 min)   [##--]
   |  > <Frage des Spiels>
   |    Oder: "Pause" -- auch das ist eine gute Wahl.
   '-----------------------------------------------
   ```

3. Fang **sofort** mit der Arbeit an. Warte nicht auf die Antwort.
   Der Mensch antwortet, während du arbeitest.
4. Am Ende prüfst du nach der Regel des Spiels und zeigst das Ergebnis im Rahmen:

   ```
   .-- dev-habits : <Spiel> -----------------------
   |  Getroffen  2 von 3   [###-]
   |  <ein Satz mit Beleg>
   '-----------------------------------------------
   ```

5. Protokolliere nur Zahlen, nie Dateinamen, Inhalte oder Antworten:
   `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/log.py" game <spiel> <treffer> <gesamt>`
   Hat der Mensch nicht geantwortet oder "Pause" gewählt:
   `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/log.py" game <spiel> skip`
   Ein übersprungenes Spiel kommentierst du nicht. Nie nachfragen, nie drängen.

### Die Spiele

| Spiel | Frage | Prüfung am Ende | treffer / gesamt |
|---|---|---|---|
| `vorhersage` | "Tipp: Welche Dateien werde ich aendern?" | nur über `git status --porcelain` gegenüber Schritt 1, nie aus der Erinnerung | getippte Dateien, die wirklich geändert wurden / tatsächlich geänderte Dateien |
| `risiko` | "Wo koennte diese Aenderung etwas kaputt machen?" | Hat ein Test diese Stelle geprüft? Nenn den Test oder sag, dass keiner sie prüft. | 1 / 1, wenn ein Test die Stelle abdeckt, sonst 0 / 1 |
| `randfall` | "Welchen Sonderfall deckt die Aufgabe nicht ab?" | Wird er jetzt behandelt? Zeig die Stelle oder den Test. | 1 / 1, wenn behandelt, sonst 0 / 1 |
| `kriterien` | "Schreib zwei Kriterien auf, BEVOR du das Ergebnis siehst." | Jedes Kriterium einzeln abhaken, wo möglich mit Testlauf. | erfüllte Kriterien / genannte Kriterien |
| `erklaeren` | "Wie wuerdest du es loesen? Zwei Saetze." | Vergleich mit deinem tatsächlichen Weg: gleich, teilweise, anders. | gleich = 2/2, teilweise = 1/2, anders = 0/2 |

Bei `risiko`, `randfall`, `kriterien` und `erklaeren` urteilst du selbst. Dann
gilt: Jedes Urteil braucht einen Beleg (Testname, Datei mit Zeile oder
Testausgabe). Ohne Beleg zählt es als 0. Ein Treffer ist kein Lob, sondern ein
Befund: Formuliere neutral, ohne Punkte, Ränge oder Serien.

Ein- und ausschalten mit `/dev-habits:gamification-mode`.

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
