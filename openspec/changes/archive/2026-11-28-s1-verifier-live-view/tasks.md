# Tasks

## 1. Prüfer

- [x] 1.1 Implementiere den deterministischen Prüfer als eigenes Modul und prüfe mit `pytest tests/test_verifier.py`, dass bekannte gültige Gitter, absichtlich kaputte Lagen, die Toleranzgrenze und n von 1 bis 30 bestehen.

## 2. Ereignisstrom und Schleife

- [x] 2.1 Implementiere Hülle, JSONL-Schreiben und den Erhalt unbekannter Felder und prüfe mit `pytest tests/test_events.py`, dass Laufnummern lückenlos sind und eine kaputte letzte Zeile den Rest nicht verfälscht.
- [x] 2.2 Implementiere die Schleife mit austauschbarem Erzeuger, Zufall und lokaler Verbesserung und prüfe mit `pytest tests/test_simulation.py`, dass derselbe Seed dieselben Urteile liefert und eine schlechtere Lage die Bestmarke nicht übernimmt.

## 3. Live-Ansicht

- [x] 3.1 Baue Server, WebSocket und die Browseransicht auf denselben Reducer und prüfe mit `pytest tests/test_replay.py tests/test_server.py`, dass die JSONL-Datei, der WebSocket und die JavaScript-Faltung denselben Zustand ergeben.
- [x] 3.2 Starte den Server lokal und prüfe im Browser, dass Kreise, rote Verstöße, die Radiuskurve, der Ticker, Pause und das Abspielen einer gespeicherten Protokolldatei sichtbar sind. Lege einen Screenshot der Live-Ansicht ab.
- [x] 3.3 Schreibe die Startanleitung in `README.md` und prüfe, dass die dort genannten Befehle zum Paket und zum Modulstart passen.

## Workflow follow-up

- Nach grünen Tests und bestandener Browserprüfung die Aufgaben abhaken und den Change archivieren, damit die dauerhaften Specs unter `openspec/specs/` entstehen.
