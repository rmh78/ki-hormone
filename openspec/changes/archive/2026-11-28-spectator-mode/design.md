# Design

## Context

Siehe proposal.md. Der Server hatte pro Verbindung einen eigenen Lauf.

## Goals / Non-Goals

**Goals:**

- Ein Lauf, viele Browser.
- Nachreichen des bisherigen Verlaufs.
- Rolle in der Ansicht, ohne sie ins Protokoll zu schreiben.

**Non-Goals:**

- Mehrere gleichzeitige Läufe.
- Eine eigene HTTP-Startroute. Start bleibt die bestehende WebSocket-Nachricht, auch für ein Skript.

## Decisions

- Ein `RunHub` pro Prozess. Start ersetzt den bisherigen Lauf, nachdem der angehalten wurde.
- Die Ereignisse des aktuellen Laufs bleiben im Speicher, bis der nächste Start sie ersetzt. Ein Browser, der nach dem Ende verbindet, sieht diesen Lauf noch. Danach folgt nichts mehr, bis ein neuer Start kommt.
- Die Rolle ist eine Steuernachricht `role` mit `starter` oder `spectator`. Sie steht nicht in der JSONL-Datei.
- Jede verbundene Verbindung darf starten, pausieren, fortsetzen und stoppen.
- Trennen einer Verbindung entfernt nur diesen Zuhörer.

## Risks / Trade-offs

- [Der Puffer hält den ganzen aktuellen Lauf] → Es ist ein Lauf, und der nächste Start leert ihn.

## Open Questions

Keine.
