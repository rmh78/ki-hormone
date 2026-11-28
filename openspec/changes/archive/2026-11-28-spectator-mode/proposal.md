# Proposal

## Why

Ein Lauf hängt an der WebSocket, die ihn gestartet hat. Ein zweiter Browser auf demselben Rechner sieht nichts, und das Schließen des Fensters beendet den Versuch.

## What Changes

- Der Server hält einen aktuellen Lauf und schickt jedes Ereignis an alle verbundenen Browser.
- Ein Browser, der während dieses Laufs dazukommt, bekommt die bisherigen Ereignisse und folgt danach live.
- Pause, Stopp und Start gelten für diesen einen Lauf, egal welcher Browser sie sendet.
- Die Ansicht zeigt, ob dieser Browser den Lauf gestartet hat oder nur zuschaut.
- Schließen einer Verbindung beendet den Lauf nicht.

## Capabilities

### New Capabilities

Keine.

### Modified Capabilities

- `live-view`: Zuschauen am zentralen Lauf, mit Rolle und nachgereichtem Verlauf.

## Impact

- Die Steuernachricht für die Rolle bleibt außerhalb der Protokolldatei.
- Zufall, lokale Verbesserung und die Modellerzeuger nutzen denselben Lauf.

## Done When

Zwei WebSocket-Clients sehen denselben Lauf. Der später verbundene Client hat den Anfang nachgereicht bekommen. Pause von ihm hält den Lauf an. Die Ansicht unterscheidet Start und Zuschauen.
