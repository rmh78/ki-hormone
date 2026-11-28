# Proposal

## Why

Die Seite bleibt nach einem Server-Neustart auf dem alten Stand stehen. Die WebSocket-Verbindung wird nur einmal aufgebaut, und der Browser darf die Seite aus dem Cache nehmen.

## What Changes

- Die Ansicht verbindet nach einem Abbruch erneut, mit Wartezeiten von 0.5 Sekunden bis höchstens 5 Sekunden.
- Nach dem Wiederverbinden übernimmt sie den aktuellen Lauf von Anfang an.
- Ein neuer Lauf schaltet die Ansicht auf diesen Lauf um, auch während einer Wiedergabe.
- Ein Indikator zeigt, ob die Verbindung steht oder neu aufgebaut wird.
- Seite, Skripte und Styles senden `Cache-Control: no-store`.

## Capabilities

### New Capabilities

### Modified Capabilities

- `live-view`: Verbindung, Umschalten auf einen neuen Lauf und kein Cache für die Seite.

## Impact

- Der Ereignisstrom und die Gruppen bleiben. Die Seite muss nach einem Neustart nicht mehr von Hand geladen werden.

## Done When

Ein abgebrochener Browser sieht den laufenden Versuch nach dem Wiederverbinden, ein neuer Lauf ersetzt den alten Stand, und die Seite kommt nicht aus dem Cache.
