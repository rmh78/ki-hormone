# Proposal

## Why

H gegen P hat auf den Seeds 0 bis 99 alle vier Maße getragen. Ob das auf frischen Seeds hält, und welches von N, A und S den Unterschied trägt, ist offen.

## What Changes

- Dieselbe Ökonomie wie der kalibrierte Vergleich, Seeds 2000 bis 2199, Gruppen H, P und K. Kontrast H minus P.
- Ablationen H−N, H−A und H−S auf denselben Seeds. Jeweils ein Politikwert fest auf 0.5, sonst wie H. Kontraste H minus jede Ablation.
- Je Gruppe die mittlere Zahl der Geduld-Neustarts und die mittlere Streuung.
- Eine Überlebenskurve der sechs Gruppen. D und C bleiben ohne neuen Hebel.

## Capabilities

### New Capabilities

### Modified Capabilities

- `hormones`: Replikation, Ablationen und die beiden Mechanismusmaße.
- `event-stream`: `hormone_state` nennt, ob der Schritt ein Geduld-Neustart war. `run_started` darf die Ablationsgruppen nennen.

## Impact

- Die Ansicht bietet weiter H, P und K. Die Voreinstellung der Nahrung bleibt 10000.
- Der bisherige Vergleich auf den Seeds 0 bis 99 bleibt unverändert.

## Done When

Die Tabelle und die Kurve entstehen aus `python -m ki_hormone.replicate`, und H−N, H−A, H−S halten genau einen Politikwert fest.
