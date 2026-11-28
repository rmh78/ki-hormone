# Spec Delta

## MODIFIED Requirements

### Requirement: Drei Gruppen
Ein Lauf MUST eine der Gruppen H, P, K, H2 oder P2 tragen können. H und H2 MUST die geloggten Zustände in die Politik lesen. P und P2 MUST die Zustände weiter berechnen und loggen, und die Politik MUST überall 0.5 lesen. K MUST die Temperatur auf 0.3 festsetzen und die Energie-Regel auslassen. Dieselbe Gruppe, derselbe Seed und derselbe Erzeuger MUST dieselben Mittelpunkte ergeben, solange das Budget die Entscheidungen nicht ändert.

#### Scenario: Placebo liest 0.5
- **WHEN** die geloggten Zustände von 0.5 abweichen und die Gruppe P oder P2 ist
- **THEN** entsprechen Streuung, Temperatur und Neustartentscheidung den festen Werten 0.5

#### Scenario: Zustandslos bleibt bei 0.3
- **WHEN** die Gruppe K ist und das Budget auf oder unter 40 Prozent des Startbudgets liegt
- **THEN** bleibt die Temperatur 0.3

### Requirement: Energie-Regel
Für H, P, H2 und P2 MUST die Temperatur-Basis 0.3 sein, wenn das Budget strikt über 40 Prozent des Startbudgets liegt. Auf oder unter dieser Schwelle MUST sie für H und P 1.0 und für H2 und P2 0.6 sein. Die Reservierung MUST davon unabhängig bleiben.

#### Scenario: Über dem Bedarf
- **WHEN** das Budget strikt über 40 Prozent des Startbudgets liegt und die Gruppe H, P, H2 oder P2 ist
- **THEN** ist die Temperatur-Basis 0.3

#### Scenario: Auf oder unter dem Bedarf
- **WHEN** das Budget auf oder unter 40 Prozent des Startbudgets liegt und die Gruppe H oder P ist
- **THEN** ist die Temperatur-Basis 1.0

### Requirement: Modelltemperatur
Beim Modellerzeuger MUST die Temperatur für H, P, H2 und P2 `T + 0.4 * (N - 0.5)` sein, begrenzt auf 0.1 bis 1.2. N MUST der Politikwert sein. K MUST 0.3 verwenden.

#### Scenario: Noradrenalin hebt nur die Modelltemperatur
- **WHEN** die Gruppe H ist, die Basis 0.3 ist und N über 0.5 liegt
- **THEN** liegt die Modelltemperatur über 0.3
- **AND** höchstens bei 1.2

### Requirement: Vergleich der Gruppen
Der Gruppenvergleich MUST H, P, K, H2 und P2 mit dem lokalen Erzeuger auf den Seeds 0 bis 99 ausführen. Alle fünf MUST n=5, dasselbe Startbudget, dieselben Schrittkosten und dasselbe `tokens_per_unit` nutzen.

#### Scenario: Tabelle
- **WHEN** der Vergleich läuft
- **THEN** entsteht die Tabelle der kalibrierten Knappheit für alle fünf Gruppen

### Requirement: Knappheit im Vergleich
Die Knappheit MUST mit Startbudget 5000, Schrittkosten 97, `tokens_per_unit` 70835 und höchstens 150 Schritten laufen. Trockene Schritte ohne diese Nahrung MUST die Energie-Schwelle erreichen können. Gruppe K MUST dabei auf Temperatur 0.3 bleiben.

#### Scenario: Parameter
- **WHEN** die Knappheit startet
- **THEN** ist das Startbudget 5000, die Schrittkosten sind 97, `tokens_per_unit` ist 70835 und die Obergrenze ist 150

#### Scenario: Schwelle und Tod
- **WHEN** lokale Schritte mit Kosten 97 und ohne Futter bei Budget 5000 weiterlaufen
- **THEN** erreicht H die Energie-Schwelle mit Temperatur 1.0
- **AND** H2 erreicht sie mit Temperatur 0.6
- **AND** K bleibt auf Temperatur 0.3

### Requirement: Gepaarte Konfidenzintervalle
Für H minus P, P minus K, H2 minus P2 und P2 minus K MUST jedes der vier Maße die mittlere gepaarte Differenz und ein 95-Prozent-Bootstrap-Intervall nennen. Das Bootstrap MUST je Kontrast und Maß 10000 Ziehungen mit Zurücklegen aus `random.Random(20261128)` ziehen. Die Grenzen MUST die sortierten Mittel an Index 250 und 9749 sein.

#### Scenario: Fester Seed
- **WHEN** dieselbe Differenz zweimal ausgewertet wird
- **THEN** sind die Intervalle gleich

#### Scenario: Konstante Differenz
- **WHEN** alle gepaarten Differenzen eines Maßes gleich sind
- **THEN** liegen beide Grenzen auf diesem Wert

### Requirement: Reproduzierbare Tabelle
`python -m ki_hormone.compare` MUST die Tabelle und die Überlebenskurve nach `docs/results/group-comparison.md` und `docs/results/survival.svg` schreiben. Der README MUST diesen Befehl und `python -m ki_hormone.calibrate` nennen.

#### Scenario: Datei
- **WHEN** der Befehl im Repo-Wurzelverzeichnis läuft
- **THEN** enthält die Tabelle die fünf Gruppen und die vier Kontraste
- **AND** die Kurve trägt Achsenbeschriftung und Legende

## ADDED Requirements

### Requirement: Kalibrierung der Nahrung
Die Kalibrierung MUST `tokens_per_unit` für Gruppe K auf den Seeds 1000 bis 1099 suchen. Startbudget MUST 5000, Schrittkosten 97, Obergrenze 150 und n=5 sein. Ein Seed MUST als überlebend zählen, wenn der Lauf die Obergrenze erreicht. Gewählt MUST der positive ganzzahlige Wert mit dem kleinsten Abstand zu 50 Überlebenden sein. Bei gleichem Abstand MUST der kleinere Wert gelten. Die Seeds 0 bis 99 MUST in der Suche nicht vorkommen.

#### Scenario: Getrennte Seeds
- **WHEN** die Kalibrierung läuft
- **THEN** verwendet sie die Seeds 1000 bis 1099
- **AND** keinen Seed von 0 bis 99

#### Scenario: Gleicher Abstand
- **WHEN** zwei Werte gleich weit von 50 Überlebenden entfernt sind
- **THEN** gilt der kleinere Wert

### Requirement: Festgeschriebener Nahrungswert
Der Gruppenvergleich MUST `tokens_per_unit` 70835 verwenden. Auf den Kalibrier-Seeds MUST dieser Wert genau 50 von 100 Seeds der Gruppe K überleben lassen.

#### Scenario: Festgeschrieben
- **WHEN** der Gruppenvergleich die Knappheit startet
- **THEN** ist `tokens_per_unit` 70835

### Requirement: Milde Knappheit
H2 MUST dieselben Politikwerte lesen wie H. P2 MUST dieselben festen Werte 0.5 lesen wie P. Auf oder unter 40 Prozent des Startbudgets MUST die Temperatur-Basis von H2 und P2 0.6 sein.

#### Scenario: H2 unter der Schwelle
- **WHEN** das Budget von H2 auf oder unter 40 Prozent des Startbudgets liegt
- **THEN** ist die Temperatur-Basis 0.6

#### Scenario: P2 liest 0.5
- **WHEN** die geloggten Zustände von 0.5 abweichen und die Gruppe P2 ist
- **THEN** liest die Politik überall 0.5
- **AND** die Temperatur-Basis auf oder unter der Schwelle ist 0.6

### Requirement: Überlebenskurve
Die Kurve MUST für jede der fünf Gruppen und für jeden Schritt von 0 bis zur Obergrenze den Anteil der Seeds zeigen, deren abgeschlossene Schritte mindestens dieser Schritt sind. Sie MUST die Achsen beschriften und eine Legende der fünf Gruppen tragen.

#### Scenario: Schritt der noch lebt
- **WHEN** ein Seed 62 Schritte abgeschlossen hat und danach stirbt
- **THEN** zählt er beim Anteil von Schritt 62
- **AND** nicht mehr beim Anteil von Schritt 63

## REMOVED Requirements

### Requirement: Referenz ohne Kosten

**Reason**: Der Vergleich ist die kalibrierte Knappheit. Die Referenz ohne Kosten bleibt im Archiv des vorherigen Vergleichs.
**Migration**: `python -m ki_hormone.compare` schreibt nur noch die kalibrierte Tabelle und die Überlebenskurve.
