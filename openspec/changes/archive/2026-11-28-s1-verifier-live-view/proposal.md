# Proposal

## Why

Das Experiment braucht zuerst einen objektiven Körper für die Aufgabe, bevor ein Modell, ein Budget oder Hormone dazukommen. Ohne einen deterministischen Prüfer, ein erweiterbares Ereignisprotokoll und eine Live-Ansicht lässt sich später nicht zeigen, dass Fortschritt nur vom Prüfer kommt und dass Läufe nachvollziehbar bleiben.

## What Changes

- Ein Prüfer für gleich große Kreise im Einheitsquadrat: Gültigkeit, erreichter gemeinsamer Radius, überlappende Paare und Randverletzungen mit Fehlergröße.
- Ein Ereignisstrom mit Zeitstempel, Laufnummer und Typ, als JSONL und gleichzeitig über WebSocket. Die Hülle bleibt offen für spätere Typen.
- Eine Live-Ansicht: Quadrat, aktuelle und beste Packung, rote Verstöße, hervorgehobene Verbesserungen, Radiuskurve, Ticker, Pause, Abspielen einer Protokolldatei, leere konfigurierbare Packomania-Referenz.
- Eine Simulationsschleife mit Zufallskandidaten, einfacher lokaler Verbesserung und austauschbarem Kandidatenerzeuger. Noch kein Sprachmodell, kein Budget, keine Hormone, keine Generationen.

## Capabilities

### New Capabilities

- `circle-packing-verifier`: Geometrische Prüfung einer Lage von n Mittelpunkten im Einheitsquadrat.
- `event-stream`: Erweiterbare Ereignishülle, JSONL-Protokoll und Live-Zustellung.
- `live-view`: Browseransicht des laufenden und des abgespielten Versuchs.
- `search-loop`: Seed-reproduzierbare Schleife mit austauschbarem Erzeuger. Nur der Prüfer übernimmt eine Verbesserung.

### Modified Capabilities

Keine. Schritt 1 führt nur neue Fähigkeiten ein.

## Impact

- Neues lokales Python-Paket und eine schlanke Browseransicht ohne GPU und ohne Cloud-Dienst.
- Protokolldateien unter `runs/` (nicht versioniert).
- Spätere Schritte hängen weitere Ereignistypen und Erzeuger an dieselbe Hülle und dieselbe Schleife.
- Keine Zahlen von Packomania werden eingetragen.

## Done When

Der Schritt ist fertig, wenn die Prüfer-Tests grün sind, ein Lauf mit Zufallskandidaten im Browser live zu sehen ist, Verstöße rot erscheinen und eine gespeicherte Protokolldatei denselben Ansichtszustand wieder ergibt wie der Live-Lauf. Der Prüfer bleibt der einzige Fortschrittsrichter.
