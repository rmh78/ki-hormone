# Proposal

## Why

Ein echter Lauf hat S sinken lassen, obwohl jede Held-out-Auswertung bestätigt wurde. Trockene Schritte hatten den Indikator 0 gesetzt. Das ist falsch, weil trockene Schritte schon N und C bewegen.

## What Changes

- sat wird nur bei einer Held-out-Auswertung aktualisiert. Bestätigt ist 1, nicht bestätigt ist 0.
- Ohne Auswertung bleibt sat unverändert.
- S geht weiter in jedem Schritt höchstens 0.01 auf sat zu.
- Temperatur, Streuung und Vorschläge bleiben unberührt.

## Capabilities

### New Capabilities

### Modified Capabilities

- `hormones`: Die Sat-Aktualisierung hängt an der Auswertung, nicht an jedem Schritt.

## Impact

- Nur die Serotonin-Aktualisierung. D, N, A, C und die Wirkungslosigkeit der Hormone bleiben.

## Done When

Zwei bestätigte Auswertungen, getrennt durch viele Schritte ohne Auswertung, lassen S nicht sinken. Eine Auswertung ohne Bestätigung senkt sat weiter.
