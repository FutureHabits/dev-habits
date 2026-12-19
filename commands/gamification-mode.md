---
description: Gamification Mode von dev-habits ein- oder ausschalten (on | off | status)
argument-hint: "[on|off]"
---

Schalte den Gamification Mode von dev-habits:

1. Führe aus: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/log.py" gamification $ARGUMENTS`
   (ohne Argument zeigt es nur den aktuellen Stand).
2. Sag dem Menschen in einem Satz, ob der Modus jetzt an oder aus ist.
3. Ist er an, erklär in höchstens zwei Sätzen: Bei Aufgaben der Größe M oder L
   gibt es reihum eine kurze Frage zur Aufgabe (Vorhersage, Risiko, Randfall,
   Kriterien, Erklären), während der Agent arbeitet; am Ende wird geprüft.
   "Pause" ist immer eine gültige Antwort.
