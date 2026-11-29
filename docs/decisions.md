# Entscheidungen

Kleine Festlegungen, die der Auftrag offen gelassen hat. Sie gelten ab dem Schritt, in dem sie hier stehen, und werden nach einem Testergebnis nicht nachgezogen.

## Abbau und Überraschung

Der Abbau läuft vor den Ereignissen des Schritts. `x` wird um `(0.5 - x) * (1 - 2^(-1/h))` verschoben. Die Halbwertszeiten stehen in `Homeostasis`: N 8, A 8, D 10, C 20, S 30. Der Deckel 0.05 gilt für den ereignisgetriebenen Anteil, nicht für die Summe mit dem Abbau.

N und A lesen dasselbe Fehler-EMA. Das Gewicht bleibt 0.1. Beide lesen es, bevor es in diesem Schritt nachzieht. Die alte Regel, N bei einem Schritt ohne Fortschritt um 0.03 zu heben, entfällt.

Ist das EMA noch 0 und der Betrag des Fehlers 0, gilt `z = 1`. Die Verschiebung ist dann 0. Ist das EMA noch 0 und der Betrag positiv, gilt das als volle Überraschung, also Verschiebung +0.03. Sonst ist `z = |delta| / EMA` und die Verschiebung `0.03 * clip(z - 1, -1, 1)`.

## Cortisol am Anschlag

Im lokalen Lauf mit Schrittkosten 97 fällt das Budget fast in jedem Schritt. Die bestehende Cortisol-Regel addiert dann 0.03. Am Wert 1 zieht die Halbwertszeit 20 nur etwa 0.017 zurück, der nächste Schub setzt den Wert wieder auf 1. C klebt deshalb am Anschlag, solange das Budget fällt. Die Halbwertszeit und die Cortisol-Regel bleiben, wie sie vorgegeben sind. Der Verlauf steht in `docs/results/homeostasis.svg`. D, N, S und A kleben in diesem Lauf nicht.

## Archive der früheren Tabellen

`group-comparison.md`, `replication.md` und `regime-comparison.md` bleiben die Zahlen des Modells vor dem Abbau. Ein frischer Lauf von H würde sie ändern. Die Tests prüfen die festgeschriebenen Zahlen und rechnen die Tabellen nicht neu.
