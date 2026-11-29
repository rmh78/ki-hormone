# Proposal

## Why

Die Hormone sollen nur dann als gestützt gelten, wenn sie eine feste Temperatur und eine einfache adaptive Regel schlagen, in einer Welt ohne überall gute feste Einstellung.

## What Changes

- Gruppen für das Temperaturgitter, für die 1/5-Regel, für UCB1 und für die Ablationen.
- Das Vorab-Kriterium steht vor dem ersten Testlauf und wird danach nicht geändert.
- `python -m ki_hormone.compare` schreibt Tabelle, Verlauf über die Wechsel und Hormonverläufe.

## Capabilities

### New Capabilities

### Modified Capabilities

- `hormones`: Gegner, Kriterium und Ausgabe.
- `event-stream`: die neuen Gruppennamen im Start.

## Impact

- D und C bleiben ohne Hebel.
- Die Energie-Regel ist in diesem Vergleich aus.
- Die frühere Knappheitstabelle wird von diesem Befehl nicht mehr erzeugt.

## Done When

Beide Seed-Blöcke sind gerechnet, und das Urteil heißt gestützt oder nicht gestützt, gemäß dem Vorab-Kriterium.
