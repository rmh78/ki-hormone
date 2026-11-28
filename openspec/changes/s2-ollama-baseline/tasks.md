# Tasks

## 1. Ollama-Erzeuger

- [ ] 1.1 Implementiere den Erzeuger gegen eine austauschbare HTTP-Schnittstelle und prüfe mit einem lokalen Testserver, dass eine JSON-Antwort zu genau n Mittelpunkten wird und ein Parse-Fehler einmal wiederholt wird.
- [ ] 1.2 Prüfe, dass ein nicht erreichbarer Dienst den Lauf mit `ollama_unreachable` beendet und kein Kandidat erfunden wird.

## 2. Vergleichsbasis

- [ ] 2.1 Hänge den Erzeuger in die vorhandene Schleife und prüfe, dass die Bestmarke nur nach dem Prüfer wechselt und Prompt sowie Ereignisse keine Hormonfelder enthalten.
- [ ] 2.2 Ergänze die Ansicht um die Wahl dieses Erzeugers und prüfe an einem Ereignis `agent_action`, dass Modellname und Ausgang sichtbar sind.

## Workflow follow-up

- Erst umsetzen, wenn Schritt 2 ausdrücklich geöffnet ist. Danach archivieren.
