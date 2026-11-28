# Spec Delta

## ADDED Requirements

### Requirement: Zwei Regime
Ein Lauf mit Regimen MUST in Regime 0 den Radius im Einheitsquadrat messen. Regime 1 MUST denselben Prüfer auf die mit Faktor 2 um (0.5, 0.5) gestreckten Mittelpunkte anwenden. Die beste Lage jedes Regimes MUST im anderen Regime höchstens 70 Prozent ihres Radius behalten. Der Erzeuger MUST das Regime nicht genannt bekommen.

#### Scenario: Quadrat-Optimum
- **WHEN** die beste Fünferpackung des Quadrats in Regime 1 bewertet wird
- **THEN** ist ihr Radius höchstens 70 Prozent des Regime-0-Werts

#### Scenario: Gestrecktes Optimum
- **WHEN** die beste Lage von Regime 1 in Regime 0 bewertet wird
- **THEN** ist ihr Radius höchstens 70 Prozent des Regime-1-Werts

### Requirement: Versteckter Zeitplan
Der erste Wechsel MUST bei Schritt 40 plus einem Versatz von −10 bis 10 liegen, danach MUST alle 40 Schritte ein Wechsel folgen, solange der Schritt in der Obergrenze liegt. Der Versatz MUST aus `Random(seed + 50003)` kommen und MUST den Zufallsstrom des Laufs nicht verbrauchen. Vor dem ersten Wechsel MUST Regime 0 gelten. Der Prompt MUST den Wechsel nicht nennen.

#### Scenario: Frühester Wechsel
- **WHEN** die Obergrenze unter 30 liegt
- **THEN** gibt es keinen Wechsel

#### Scenario: Kein Hinweis
- **WHEN** der Prompt den aktuellen Bestwert nennt
- **THEN** enthält er weder das Wort Regime noch das Wort Wechsel

### Requirement: Neubewertung
Beim Wechsel MUST der Bestwert der bisherigen Mittelpunkte im neuen Regime neu gesetzt werden. Die bestätigte Nahrungsmarke derselben Mittelpunkte MUST ebenfalls neu gesetzt werden. Held-out-Radien und Kandidatenradius MUST im aktuellen Regime gemessen werden.

#### Scenario: Bestwert fällt
- **WHEN** ein Wechsel eine vorhandene Bestlage trifft
- **THEN** trägt `regime_changed` den alten und den neuen Radius

### Requirement: Maße der wechselnden Welt
Der Vergleich MUST H, P, K, H−N und H−A auf den Seeds 3000 bis 3199 ausführen. Budget MUST 5000, Kosten 97, n=5 und die Obergrenze 200 sein. Die Nahrung MUST der kalibrierte Wert dieser Welt sein. Zu den vier bisherigen Maßen MUST der mittlere Regime-Score und die Erholungszeit kommen. Kontraste MUST H−P, H−K, P−K, H−(H−A) und H−(H−N) sein, mit dem bisherigen Bootstrap. D und C MUST keinen neuen Hebel bekommen.

#### Scenario: Frische Seeds
- **WHEN** der Vergleich läuft
- **THEN** sind die Seeds 3000 bis 3199
- **AND** kein Seed aus 0 bis 99, 1000 bis 1099 oder 2000 bis 2199 kommt vor

### Requirement: Erholung und Regime-Score
Der Regime-Score MUST der Mittelwert des Bestwerts am Ende jedes ausgeführten Schritts sein. Die Erholung eines Wechsels mit positivem Vorwert MUST die Schritte bis 80 Prozent dieses Vorwerts zählen, höchstens bis zum nächsten Wechsel oder bis zur Obergrenze. Ein Seed ohne solchen Wechsel MUST die Obergrenze als Erholung bekommen.

#### Scenario: Drei Schritte
- **WHEN** das Ziel am Ende des zweiten Schritts nach dem Wechsel erreicht ist
- **THEN** ist die Erholung 3, wenn der Wechselschritt der erste Schritt ist

### Requirement: Verlauf von N und A
Für Gruppe H MUST der mittlere Verlauf von N und A von 10 Schritten vor einem Wechsel bis 30 Schritte danach als Grafik entstehen. Die Grafik MUST die Achsen beschriften und N und A in der Legende nennen. `python -m ki_hormone.shifting` MUST die Tabelle nach `docs/results/regime-comparison.md` und die Grafik nach `docs/results/regime-hormones.svg` schreiben.

#### Scenario: Beschriftung
- **WHEN** die Grafik geschrieben wird
- **THEN** nennt sie die relative Schrittachse, die Zustandsachse, N und A

### Requirement: Kalibrierung der wechselnden Welt
Die Suche MUST `tokens_per_unit` für Gruppe K auf den Seeds 1000 bis 1099 so wählen, dass etwa 50 von 100 die Obergrenze 200 erreichen. Budget MUST 5000 und die Kosten 97 sein. Die Regel MUST dieselbe sein wie bei der bisherigen Kalibrierung: kleinster Abstand zu 50, bei Gleichstand der kleinere Wert. Das Ergebnis MUST in `docs/results/regime-calibration.md` stehen.

#### Scenario: Hälfte
- **WHEN** die Suche endet
- **THEN** ist der gewählte Wert der mit dem kleinsten Abstand zu 50 Überlebenden

### Requirement: Festgeschriebene Nahrung
Der Vergleich MUST `tokens_per_unit` 110042 nutzen. Auf den Seeds 1000 bis 1099 MUST dieser Wert 50 von 100 Läufen der Gruppe K über die Obergrenze 200 bringen.

#### Scenario: Wiederholte Suche
- **WHEN** die Suche auf diesen Seeds wiederholt wird
- **THEN** ist der gewählte Wert 110042
- **AND** 50 Seeds überleben
