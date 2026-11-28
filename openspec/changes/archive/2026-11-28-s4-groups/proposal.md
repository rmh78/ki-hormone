# Proposal

## Why

Die fünf Zustände sind beobachtet. Jetzt sollen sie in drei Gruppen auf die Vorschläge wirken, damit Hormone und Energie-Regel getrennt sichtbar werden.

## What Changes

- Gruppe H lässt die Hormone wirken und schaltet die Energie-Regel an.
- Gruppe P berechnet und loggt die Hormone, die Politik liest überall 0.5, die Energie-Regel bleibt an.
- Gruppe K hält die Temperatur auf 0.3 und schaltet die Energie-Regel aus.
- A skaliert die lokale Schrittweite mit `(0.5 + A)`. N skaliert nur dort die Streuung. Beim Modell wirkt N nur über die Temperatur.
- Nach `5 + round(20 * S)` Schritten ohne angenommene Verbesserung startet der lokale Erzeuger zufällig neu. Der Modellerzeuger verliert die Historie und bekommt einen seed-abhängigen Zufallsstart.
- μ ist der Mittelwert der tatsächlich abgebuchten Tokens der letzten fünf Schritte, Start 100. Die Reservierung bleibt die bisherige.
- Der Vergleich der Gruppen läuft mit dem lokalen Erzeuger. Ablationen einzelner Hormone gehören nicht hierher.

## Capabilities

### New Capabilities

### Modified Capabilities

- `hormones`: Gruppen, Kopplung, Energie-Regel, μ und der Vergleich.
- `event-stream`: `run_started` nennt die Gruppe, `hormone_state` nennt μ.
- `live-view`: Die Gruppe ist sichtbar, die Seite scrollt nicht.

## Impact

- Ein Lauf ohne Gruppe bleibt Beobachtung. Der Server setzt fehlende Gruppen auf H.
- D und C ändern die Vorschläge in diesem Schritt nicht.

## Done When

H, P und K unterscheiden sich an den festgelegten Stellen, P entspricht festen 0.5, und die Seite zeigt die Gruppe ohne Scrollen.
