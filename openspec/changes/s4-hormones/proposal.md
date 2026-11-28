# Proposal

## Why

Das Experiment will prüfen, ob langsame Zustandsvariablen dem Agenten einen inneren Antrieb geben. Dafür müssen die fünf Hormone, die Energie-Regel und die drei Kontrollen festliegen, bevor irgendwer sie implementiert.

## What Changes

- Fünf Zustände: D für den Belohnungsvorhersagefehler, N für Exploration und Wachheit, S für Geduld, A für Lernrate und Unsicherheit, C für Stress.
- Oberhalb des Bedarfs R = 40 Prozent des Startbudgets ist die Politik risikoavers bei Temperatur 0.3, darunter risikofreudig bei Temperatur 1.0. Die erwartete Ausgabe über 50 Schritte bleibt gleich, die Streuung steigt.
- Kontrollen: Placebo, Ablation einzelner Hormone und eine Variante ohne Zustandsabhängigkeit.
- Die Verläufe sind live sichtbar.

## Capabilities

### New Capabilities

- `hormones`: Zustände, Energie-Regel und Kontrollbedingungen.

### Modified Capabilities

- `event-stream`: `hormone_state` trägt die fünf Werte und die Temperatur.
- `live-view`: Die fünf Verläufe und die aktive Kontrolle sind sichtbar.

## Impact

- Baut auf Agent und Tokenbudget auf. Schritt 1 bis 3 ändern ihre abgeschlossene Bedeutung nicht.
- Die genauen Update-Koeffizienten sind ein austauschbarer Default in design.md. Grenzen, Richtung und die Energie-Regel sind verbindlich.

## Done When

Der Schritt ist fertig, wenn dieselbe Historie als volle Bedingung, als Placebo, als Ablation jedes einzelnen Hormons und ohne Zustandsabhängigkeit laufen kann, die Temperatur der Regel R folgt, die erwartete Ausgabe über 50 Schritte gleich bleibt, die Streuung bei Temperatur 1.0 höher ist und Placebo die Vorschläge nicht verändert.
