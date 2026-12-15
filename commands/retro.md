---
description: Kurze Retro der Session mit dev-habits
---

Führe eine kurze Retrospektive dieser Session durch:

1. Lies das Logbuch: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/log.py" history`
   und die Korrekturen dieser Session in ~/.dev-habits/log.jsonl.
2. Fasse in höchstens drei Sätzen zusammen: Wie gut lagen deine
   Größenschätzungen? Wo hast du korrigiert werden müssen?
3. Kam eine Korrektur mehrfach vor, schlag genau eine neue Regel für
   CLAUDE.md vor. Ändere nichts ohne Zustimmung.
4. Stell genau eine offene Frage zur Session, zum Beispiel:
   "Was ist dir in dieser Session an deiner Arbeitsweise aufgefallen?"
   Keine suggestiven Fragen.
5. Frag zum Schluss: "Wie fokussiert warst du, von 1 bis 5?"
   und protokolliere die Antwort mit
   `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/log.py" focus <zahl>`.
