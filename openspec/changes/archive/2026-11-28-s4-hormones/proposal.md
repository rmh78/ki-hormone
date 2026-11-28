# Proposal

## Why

Das Experiment will prüfen, ob langsame Zustandsvariablen dem Agenten einen inneren Antrieb geben. Dafür müssen die fünf Hormone, die Energie-Regel und die drei Kontrollen festliegen, bevor irgendwer sie implementiert.

## What Changes

- Fünf Zustände: D für den Belohnungsvorhersagefehler, N für Exploration, S für langsame Zufriedenheit, A für den Fehler, C für Stress.
- Eine angenommene Verbesserung des Prüfers speist D, N, A und den Anstieg von C. Die Held-out-Bestätigung speist S und das Absinken von C.
- In diesem Schritt werden die Zustände nur berechnet, geloggt und angezeigt. Temperatur, Streuung und Neustarts bleiben unverändert.
- Die Verläufe sind live sichtbar.

## Capabilities

### New Capabilities

- `hormones`: Zustände, Energie-Regel und Kontrollbedingungen.

### Modified Capabilities

- `event-stream`: `hormone_state` trägt die fünf Werte und die Temperatur.
- `live-view`: Die fünf Verläufe und die aktive Kontrolle sind sichtbar.

## Impact

- Baut auf Agent und Tokenbudget auf. Schritt 1 bis 3 ändern ihre abgeschlossene Bedeutung nicht.
- Die genauen Update-Koeffizienten sind ein austauschbarer Default in design.md. Grenzen, Richtung und die Energie-Regel sind verbindlich.

## Done When

Der Schritt ist fertig, wenn dieselbe Historie dieselben fünf Verläufe ergibt, S nur der Held-out-Bestätigung folgt, C die festgelegten Auslöser hat und die Vorschläge unverändert bleiben. Die Kopplung an die Politik ist ein späterer Schritt.
