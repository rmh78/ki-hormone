# Proposal

## Why

Noradrenalin ist unter der alten Regel am Anschlag kleben geblieben, weil fast jeder Schritt kein Fortschritt war. Ein Abbau zum Grundwert und eine Reaktion auf Überraschung sollen die Zustände beweglich halten.

## What Changes

- D, N, S, A und C bauen sich vor den Ereignissen eines Schritts zum Grundwert 0.5 ab.
- Die Halbwertszeiten sind Konfiguration: N 8, A 8, D 10, C 20, S 30.
- N folgt der Überraschung `|delta| / EMA` statt der Schritte ohne Fortschritt. Das Maximum bleibt ±0.03.
- A, S und die übrigen Regeln bleiben, zuzüglich des Abbaus.
- Ein Lauf ohne Ereignisse kehrt zu 0.5 zurück. Der lokale Verlauf wird gezeichnet.

## Capabilities

### New Capabilities

### Modified Capabilities

- `hormones`: Abbau, Überraschung für N, Verlauf ohne Kleben von D, N, S und A.

## Impact

- D und C bekommen keinen neuen Hebel.
- Die Tabellen aus den früheren Vergleichen bleiben als Archiv stehen und werden nicht neu gerechnet.
- Cortisol kann bei ständig fallendem Budget am Wert 1 liegen, weil der Schub größer ist als der Abbau am Anschlag.

## Done When

Ohne Ereignisse liegen alle fünf Zustände wieder bei 0.5, und der gezeichnete Lauf zeigt D, N, S und A nicht am Rand.
