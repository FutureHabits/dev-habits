---
description: Kurze Retro der Session mit dev-habits
---

Führe eine kurze Retrospektive dieser Session durch:

1. Lies das Logbuch: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/log.py" history`
   und die Korrekturen dieser Session in ~/.dev-habits/log.jsonl.
2. Zeig die Zahlen in diesem ASCII-Rahmen, als Codeblock:

   ```
   .-- dev-habits retro ---------------------------
   |  Aufgaben     4
   |  Schaetzung   [###-]  3/4 richtig
   |  Korrekturen  2  (tests)
   '-----------------------------------------------
   ```

   Die Leiste hat vier Felder und zeigt den Anteil richtiger Schätzungen.
   Nur ASCII-Zeichen, höchstens vier Zeilen im Rahmen.
   Darunter fasst du in höchstens drei Sätzen zusammen: Wie gut lagen deine
   Größenschätzungen? Wo hast du korrigiert werden müssen?
3. Kam eine Korrektur mehrfach vor, schlag genau eine neue Regel für
   CLAUDE.md vor. Ändere nichts ohne Zustimmung.
4. Stell genau eine offene Frage zur Session, zum Beispiel:
   "Was ist dir in dieser Session an deiner Arbeitsweise aufgefallen?"
   Keine suggestiven Fragen.
5. Frag zum Schluss: "Wie fokussiert warst du, von 1 bis 5?"
   und protokolliere die Antwort mit
   `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/log.py" focus <zahl>`.

## 6. Optional: eine Zeile ins Memory

Nur wenn du ein eigenes Memory-Werkzeug hast (zum Beispiel Tools mit
`memory` im Namen). Hast du keins, überspring diesen Schritt still.

1. Hol die Zeile: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/log.py" today`
2. Zeig sie dem Menschen wörtlich und frag:
   "Soll ich das in dein Memory schreiben?"
3. Schreib nur bei einem klaren Ja, genau diese eine Zeile, in die Datei,
   die die Memory-Regeln deiner Umgebung für so etwas vorsehen.
   Keine Projektnamen, keine Korrekturthemen, keine Fokuswerte.
4. Steht für heute schon eine dev-habits-Zeile im Memory, ersetze sie,
   statt eine zweite anzulegen.
5. Wird das Schreiben abgelehnt, versuch es nicht noch einmal.

Schreib diese Zeile nie in CLAUDE.md, in eine Datei im Repository oder
nach ~/.claude. Kein Memory-Werkzeug heißt: kein Schreiben.
