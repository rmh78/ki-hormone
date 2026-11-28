# Proposal

## Why

In einer festen Aufgabe ist eine feste Strategie kaum zu schlagen. Neuromodulation sollte sich lohnen, wenn die Umwelt wechselt. D und C bleiben in diesem Schritt ohne Hebel.

## What Changes

- Zwei versteckte Regime. Der Wechsel entwertet die bisher beste Lösung um mindestens 30 Prozent.
- Nahrung und Held-out gelten im aktuellen Regime. Der Bestwert wird beim Wechsel neu bewertet.
- Die Nahrung wird neu kalibriert, Obergrenze 200, Kalibrier-Seeds 1000 bis 1099, Gruppe K etwa zur Hälfte.
- Vergleich auf den Seeds 3000 bis 3199 mit H, P, K, H−A und H−N.
- Die Live-Ansicht zeichnet jeden Wechsel als senkrechte Linie in die bestehenden Kurven.

## Capabilities

### New Capabilities

### Modified Capabilities

- `hormones`: Regime, Maße, Kontraste und der Verlauf von N und A.
- `token-budget`: Nahrung und Held-out im aktuellen Regime.
- `event-stream`: Ereignis `regime_changed`, Schritt und Bestwert im Zustand.
- `live-view`: senkrechte Linie, ohne neues Seitenelement.

## Impact

- Der bisherige Vergleich auf den Seeds 0 bis 99 und die Replikation bleiben unverändert.
- Die Voreinstellung der Nahrung bleibt 10000. Ein Live-Lauf nutzt die Regime.

## Done When

Die Streckung entwertet beide Optima um mindestens 30 Prozent, und Tabelle, Kalibrierung und Hormonkurve entstehen aus den festgelegten Seeds.
