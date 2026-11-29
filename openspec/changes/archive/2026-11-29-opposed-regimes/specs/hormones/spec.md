# Spec Delta

## MODIFIED Requirements

### Requirement: Zwei Regime
Ein Lauf mit Regimen im Modus Streckung MUST in Regime 0 den Radius im Einheitsquadrat messen. Regime 1 MUST denselben Prüfer auf die mit Faktor 2 um (0.5, 0.5) gestreckten Mittelpunkte anwenden. Die beste Lage jedes Regimes MUST im anderen Regime höchstens 70 Prozent ihres Radius behalten. Der Erzeuger MUST das Regime nicht genannt bekommen. Dieser Modus MUST die Voreinstellung bleiben.

#### Scenario: Quadrat-Optimum
- **WHEN** die beste Fünferpackung des Quadrats in Regime 1 bewertet wird
- **THEN** ist ihr Radius höchstens 70 Prozent des Regime-0-Werts

#### Scenario: Gestrecktes Optimum
- **WHEN** die beste Lage von Regime 1 in Regime 0 bewertet wird
- **THEN** ist ihr Radius höchstens 70 Prozent des Regime-1-Werts

## ADDED Requirements

### Requirement: Abschaltbare Energie-Regel
Die Energie-Regel MUST abschaltbar sein. Ist sie aus, MUST die Temperatur-Basis auch auf oder unter 40 Prozent des Startbudgets die gesetzte feste Temperatur bleiben, oder 0.3, wenn keine feste Temperatur gesetzt ist. Die Voreinstellung MUST die bisherige Regel sein.

#### Scenario: Aus unter der Schwelle
- **WHEN** die Energie-Regel aus ist, die feste Temperatur 0.2 ist und das Budget unter der Schwelle liegt
- **THEN** bleibt die Temperatur-Basis 0.2

### Requirement: Gegenläufige Regime
Im Modus opposed MUST Regime 0 die Mittelpunkte logistisch um 0.5 mit Breite 0.2 stauchen. Regime 1 MUST sie auf ein Raster der Weite 0.28 legen und diese Lage bewerten. Die Kalibrierung MUST die Energie-Regel auslassen. Jede Temperatur aus 0.1, 0.2, 0.3, 0.5, 0.7 und 1.0 MUST in mindestens einem Einzelregime schlechter sein als die beste dort. Schlechter MUST heißen, dass das gepaarte 95-%-Intervall die 0 nicht enthält. Die Seeds MUST außerhalb der Blöcke 4000 und 5000 liegen.

#### Scenario: Raster
- **WHEN** ein Wert auf das Raster 0.28 gelegt wird
- **THEN** liegt er auf einem Vielfachen von 0.28 oder auf dem Rand des Quadrats

#### Scenario: Beleg
- **WHEN** die festgeschriebene Kalibrierung gelesen wird
- **THEN** ist jede der sechs Temperaturen in mindestens einem Regime schlechter als die beste dort
