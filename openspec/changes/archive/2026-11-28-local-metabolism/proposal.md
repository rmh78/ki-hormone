# Proposal

## Why

Der lokale Erzeuger bucht nichts ab. Im Gruppenvergleich bleibt das Budget über der Energie-Schwelle, P und K fallen zusammen, und zwanzig Seeds tragen den Unterschied von H und P nicht.

## What Changes

- Ein lokaler Schritt kann feste Kosten abbuchen. Die Knappheit nutzt 97 Tokens. Das Futter bleibt die bestehende Regel.
- Die Knappheit startet mit Budget 5000 und höchstens 150 Schritten, damit die Schwelle und der Tod erreichbar sind.
- Referenz bleibt Budget 100000 ohne Schrittkosten und höchstens 80 Schritte.
- Beide Läufe nutzen dieselben 100 Seeds. Die Maße sind vorher festgelegt. H−P und P−K bekommen ein Bootstrap-Intervall.
- `python -m ki_hormone.compare` schreibt die Tabelle nach `docs/results/group-comparison.md`.

## Capabilities

### New Capabilities

### Modified Capabilities

- `hormones`: Schrittkosten des lokalen Erzeugers und der gepaarte Vergleich.

## Impact

- Läufe ohne gesetzte Schrittkosten bleiben wie bisher, auch in der Ansicht.
- Ein Zuschlag nach der Streuung gehört nicht dazu.

## Done When

Trockene lokale Schritte mit Kosten 97 senken das Konto, die Schwelle ist erreichbar, und beide Tabellen sind aus dem Befehl reproduzierbar.
