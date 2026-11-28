# Spec Delta

## MODIFIED Requirements

### Requirement: Vergleich der Gruppen
Der Gruppenvergleich MUST die Konfigurationen Knappheit und Referenz mit dem lokalen Erzeuger ausführen. Beide MUST n=5, die Seeds 0 bis 99 und in H, P und K dieselben Seeds nutzen.

#### Scenario: Tabelle
- **WHEN** der Vergleich läuft
- **THEN** entstehen die Tabellen Knappheit und Referenz

## ADDED Requirements

### Requirement: Simulierte Schrittkosten
Ein lokaler Schritt mit positiven Schrittkosten MUST diese feste Zahl vor dem Futter abbuchen, wenn das Konto sie deckt. Die Nahrung MUST die bestehende Belohnungsregel bleiben. Schrittkosten 0 MUST das Konto nicht wegen des Schritts senken. Reicht das Konto nicht, MUST der Agent ohne neuen Vorschlag sterben. Ein Zuschlag nach der Streuung MUST nicht entstehen.

#### Scenario: Fixe 97
- **WHEN** ein lokaler Schritt Kosten 97 hat und das Konto sie deckt
- **THEN** sinkt das Konto vor dem Futter um 97

#### Scenario: Futter bleibt
- **WHEN** der Prüfer dabei einen Radiuszuwachs meldet
- **THEN** beträgt der Sofortanteil 75 Prozent der Belohnung

#### Scenario: Verbrauch
- **WHEN** der erste lokale Schritt 97 abbucht
- **THEN** ist μ 97

#### Scenario: Nicht gedeckt
- **WHEN** das Restkonto unter den Schrittkosten liegt
- **THEN** stirbt der Agent
- **AND** es gibt keinen neuen Vorschlag

#### Scenario: Keine Kosten
- **WHEN** die Schrittkosten 0 sind und der Schritt kein Futter bringt
- **THEN** bleibt das Konto stehen

### Requirement: Knappheit im Vergleich
Die Knappheit MUST mit Startbudget 5000, Schrittkosten 97 und höchstens 150 Schritten laufen. Trockene Schritte MUST die Energie-Schwelle erreichen können, und weiteres Austrocknen MUST den Tod erreichen können. Gruppe K MUST dabei auf Temperatur 0.3 bleiben.

#### Scenario: Parameter
- **WHEN** die Knappheit startet
- **THEN** ist das Startbudget 5000, die Schrittkosten sind 97 und die Obergrenze ist 150

#### Scenario: Schwelle und Tod
- **WHEN** lokale Schritte mit Kosten 97 und ohne Futter bei Budget 5000 weiterlaufen
- **THEN** erreicht H die Energie-Schwelle
- **AND** K bleibt auf Temperatur 0.3
- **AND** ein späterer Schritt findet kein deckendes Restkonto und der Agent stirbt

### Requirement: Referenz ohne Kosten
Die Referenz MUST mit Startbudget 100000, Schrittkosten 0 und höchstens 80 Schritten laufen.

#### Scenario: Parameter
- **WHEN** die Referenz startet
- **THEN** ist das Startbudget 100000, die Schrittkosten sind 0 und die Obergrenze ist 80

### Requirement: Kennzahlen der Gruppen
Jede Gruppe MUST Mittelwert und Stichprobenstreuung von genau vier Maßen nennen: bester bestätigter Held-out-Radius, überlebte Schritte, Todesanteil und Endbudget. Der Todesanteil MUST der Mittelwert von 0 und 1 sein. Weitere Maße MUST nicht hinzukommen.

#### Scenario: Vier Maße
- **WHEN** eine Gruppe zusammengefasst wird
- **THEN** liegen genau diese vier Maße als Mittelwert und Streuung vor

### Requirement: Gepaarte Konfidenzintervalle
Für H minus P und für P minus K MUST jedes der vier Maße die mittlere gepaarte Differenz und ein 95-Prozent-Bootstrap-Intervall nennen. Das Bootstrap MUST je Kontrast und Maß 10000 Ziehungen mit Zurücklegen aus `random.Random(20261128)` ziehen. Die Grenzen MUST die sortierten Mittel an Index 250 und 9749 sein.

#### Scenario: Fester Seed
- **WHEN** dieselbe Differenz zweimal ausgewertet wird
- **THEN** sind die Intervalle gleich

#### Scenario: Konstante Differenz
- **WHEN** alle gepaarten Differenzen eines Maßes gleich sind
- **THEN** liegen beide Grenzen auf diesem Wert

### Requirement: Reproduzierbare Tabelle
`python -m ki_hormone.compare` MUST beide Tabellen und die Intervalle nach `docs/results/group-comparison.md` schreiben. Der README MUST diesen Befehl nennen.

#### Scenario: Datei
- **WHEN** der Befehl im Repo-Wurzelverzeichnis läuft
- **THEN** enthält die Datei Knappheit, Referenz und die Intervalle
