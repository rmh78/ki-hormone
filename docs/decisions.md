# Entscheidungen

Kleine Festlegungen, die der Auftrag offen gelassen hat. Sie gelten ab dem Schritt, in dem sie hier stehen, und werden nach einem Testergebnis nicht nachgezogen.

## Abbau und Überraschung

Der Abbau läuft vor den Ereignissen des Schritts. `x` wird um `(0.5 - x) * (1 - 2^(-1/h))` verschoben. Die Halbwertszeiten stehen in `Homeostasis`: N 8, A 8, D 10, C 20, S 30. Der Deckel 0.05 gilt für den ereignisgetriebenen Anteil, nicht für die Summe mit dem Abbau.

N und A lesen dasselbe Fehler-EMA. Das Gewicht bleibt 0.1. Beide lesen es, bevor es in diesem Schritt nachzieht. Die alte Regel, N bei einem Schritt ohne Fortschritt um 0.03 zu heben, entfällt.

Ist das EMA noch 0 und der Betrag des Fehlers 0, gilt `z = 1`. Die Verschiebung ist dann 0. Ist das EMA noch 0 und der Betrag positiv, gilt das als volle Überraschung, also Verschiebung +0.03. Sonst ist `z = |delta| / EMA` und die Verschiebung `0.03 * clip(z - 1, -1, 1)`.

## Cortisol am Anschlag

Im lokalen Lauf mit Schrittkosten 97 fällt das Budget fast in jedem Schritt. Die bestehende Cortisol-Regel addiert dann 0.03. Am Wert 1 zieht die Halbwertszeit 20 nur etwa 0.017 zurück, der nächste Schub setzt den Wert wieder auf 1. C klebt deshalb am Anschlag, solange das Budget fällt. Die Halbwertszeit und die Cortisol-Regel bleiben, wie sie vorgegeben sind. Der Verlauf steht in `docs/results/homeostasis.svg`. D, N, S und A kleben in diesem Lauf nicht.

## Energie-Regel und feste Temperatur

`RunConfig.energy_rule` kann die Energie-Regel abschalten. Voreinstellung `None` lässt sie wie bisher: an für H, P und die Ablationen, aus für K. Ist sie aus, bleibt die Temperatur-Basis auch unter der Schwelle bei `fixed_temperature` oder sonst bei 0.3. Die Kalibrierung der gegenläufigen Welt schaltet sie für alle Läufe aus, weil die heiße Basis den Vergleich verwischt. Budget und Tod bleiben.

Für die Hormon-Gruppen im entscheidenden Vergleich gilt dieselbe Abschaltung. Die Basis ist dann 0.45, damit `(0.5+N)*(0.5+A)` das Band von etwa 0.11 bis 1.01 abdeckt und sowohl 0.2 als auch 0.9 erreichbar sind. Feste Temperaturen ignorieren die Hormone und setzen T genau. Placebo bei Basis 0.3 fällt mit der festen Temperatur 0.3 zusammen.

## Gegenläufige Welt

Regime 0 staucht die Mittelpunkte logistisch um 0.5, Breite 0.2. Regime 1 legt sie auf ein Raster der Weite 0.28. Der Streckmodus mit Faktor 2 bleibt der bisherige und ist die Voreinstellung. Die Iterationen und der Beleg stehen in `docs/results/opposed-calibration.md`. Auf dem Gitter ist die beste Temperatur in Regime 0 die 0.3, in Regime 1 die 1.0. 0.2 ist von 0.3 nicht getrennt. 0.7 ist in Regime 1 schlechter, das Intervall beginnt bei 0.001.

## Archive der früheren Tabellen

`group-comparison.md`, `replication.md` und `regime-comparison.md` bleiben die Zahlen des Modells vor dem Abbau. Ein frischer Lauf von H würde sie ändern. Die Tests prüfen die festgeschriebenen Zahlen und rechnen die Tabellen nicht neu.
