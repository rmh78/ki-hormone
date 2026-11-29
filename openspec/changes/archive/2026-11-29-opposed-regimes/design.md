# Design

## Decisions

Die Energie-Regel bleibt die Voreinstellung. `energy_rule=False` hält die Basis auch unter der Schwelle fest. `fixed_temperature` setzt diese Basis.

Regime 0 ist eine logistische Stauchung der Breite 0.2 um 0.5. Regime 1 schnappt auf ein Raster der Weite 0.28. Beides ist milder als die Streckung mit Faktor 2: im Wechsel liegt die Erholung bei etwa 15 bis 32 Schritten.

Eine Verschiebung und mehrere Potenzen haben 0.5 nicht stabil getrennt. Das Raster tut es. Die Iterationen stehen in der Kalibrierdatei.

## Consequences

Auf dem Gitter gewinnt in Regime 0 die Temperatur 0.3, nicht 0.2. 0.2 ist davon nicht getrennt. In Regime 1 gewinnt 1.0. 0.7 ist schlechter, das Intervall beginnt knapp über 0.
