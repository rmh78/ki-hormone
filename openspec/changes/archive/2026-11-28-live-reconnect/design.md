# Design

## Context

Siehe proposal.md. Der Server schickt den bisherigen Lauf schon an jede neue Verbindung. Der Browser hat das nach einem Abbruch nicht mehr angefordert.

## Goals / Non-Goals

**Goals:**

- Wiederverbinden ohne Nachladen.
- Den aktuellen Lauf vollständig nachziehen.
- Einen neuen Lauf sofort zeigen.

**Non-Goals:**

- Mehrere Läufe gleichzeitig.
- Eine Wiedergabe über einen neuen Live-Lauf zu legen.

## Decisions

Die Wartezeit ist `min(500 * 2^Versuch, 5000)` Millisekunden. Versuch 0 wartet 0.5 Sekunden. Ein Klick auf Start verbindet sofort.

`run_started` setzt die Ansicht zurück und beendet eine laufende Wiedergabe. Die Ereignisse davor gehören zum vorigen Lauf.

Kommt nach dem Verbinden kein Lauf, löscht die Ansicht einen alten Live-Stand. Eine vom Betrachter geladene Wiedergabe bleibt, bis ein neuer Lauf startet.

`Cache-Control: no-store` gilt für `/` und `/static/`. Ein bereits geöffnetes Fenster holt das neue Skript erst beim nächsten Laden. Danach übersteht es einen Neustart ohne Reload.

## Risks / Trade-offs

- [Das erste Laden nach diesem Schritt ist noch ein Reload] → Erst das neue Skript kann wiederverbinden.
