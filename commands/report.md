---
description: dev-habits-Report mit Kennzahlen erstellen (ohne Rohdaten)
---

Erstelle den dev-habits-Report:

1. Führe aus: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/log.py" report > dev-habits-report.json`
   im aktuellen Verzeichnis.
2. Führe aus: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/log.py" view`
   und zeig dem Menschen die Ausgabe **wörtlich und vollständig in einem
   Codeblock** (drei Backticks davor und danach, ohne Sprachangabe), damit die
   Balken ausgerichtet bleiben. Nichts weglassen, umformulieren oder ergänzen.
3. Sag in einem Satz, dass die Grafik und `dev-habits-report.json` nur
   Kennzahlen enthalten und er die Datei prüfen soll, bevor er sie weitergibt.
   Zeig den JSON-Inhalt nur, wenn der Mensch danach fragt.
