# Proposal

## Why

Schritt 1 sucht ohne Modell. Der nächste Vergleich braucht genau einen Agenten, der Kandidaten vorschlägt, aber noch keine Hormone und kein Budget hat. Sonst lässt sich später nicht trennen, was das Modell kann und was die Zustandsvariablen ändern.

## What Changes

- Ein Erzeuger, der ein lokales Ollama-Modell fragt und Mittelpunkte zurückgibt.
- Dieselbe Schleife und derselbe Prüfer wie in Schritt 1. Der Erzeuger bleibt austauschbar.
- Keine Hormonwerte im Prompt und in den Ereignissen.
- Kein Cloud-Modell und kein automatisches Herunterladen eines Modells.

## Capabilities

### New Capabilities

- `ollama-agent`: Ein lokaler Sprachmodell-Erzeuger als Vergleichsbasis ohne Hormone.

### Modified Capabilities

- `search-loop`: Der Ollama-Erzeuger setzt an derselben Schnittstelle an wie Zufall und lokale Verbesserung.
- `event-stream`: Ein `agent_action` trägt Modellname und Ausgang der Anfrage.

## Impact

- Braucht ein lokal laufendes Ollama. Der Versuch startet nicht, wenn die Adresse fehlt oder das Modell nicht antwortet.
- Prüfer, Protokoll und Ansicht aus Schritt 1 bleiben die Grundlage.
- Noch kein Tokenbudget und keine Hormone.

## Done When

Der Schritt ist fertig, wenn ein Lauf Kandidaten nur über die Erzeugerschnittstelle von einem lokalen Ollama-Modell holt, die Ereignisse keine Hormonfelder enthalten, ein nicht erreichbares Ollama den Lauf sichtbar beendet und eine Verbesserung nur entsteht, wenn der Prüfer einen größeren gültigen Radius meldet.
