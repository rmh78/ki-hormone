# Spec Delta

## MODIFIED Requirements

### Requirement: Keine Wirkung auf Vorschläge
Ein Lauf ohne Gruppe MUST die Temperatur, die Streuung, die Neustarts und die vorgeschlagenen Mittelpunkte nicht aus den Hormonwerten ändern. Die Geduld MUST nur geloggt werden.

#### Scenario: Gleicher Vorschlag
- **WHEN** ein Lauf ohne Gruppe Hormone fortschreibt
- **THEN** bleiben Temperatur und vorgeschlagene Mittelpunkte die des Erzeugers
- **AND** die Geduld steht nur im Ereignis

## ADDED Requirements

### Requirement: Drei Gruppen
Ein Lauf MUST eine der Gruppen H, P oder K tragen können. H MUST die geloggten Zustände in die Politik lesen und die Energie-Regel anwenden. P MUST die Zustände weiter berechnen und loggen, die Politik MUST überall 0.5 lesen, und die Energie-Regel MUST an bleiben. K MUST die Temperatur auf 0.3 festsetzen und die Energie-Regel auslassen. Dieselbe Gruppe, derselbe Seed und derselbe Erzeuger MUST dieselben Mittelpunkte ergeben.

#### Scenario: Placebo liest 0.5
- **WHEN** die geloggten Zustände von 0.5 abweichen und die Gruppe P ist
- **THEN** entsprechen Streuung, Temperatur und Neustartentscheidung den festen Werten 0.5

#### Scenario: Zustandslos bleibt bei 0.3
- **WHEN** die Gruppe K ist und das Budget auf oder unter 40 Prozent des Startbudgets liegt
- **THEN** bleibt die Temperatur 0.3

### Requirement: Energie-Regel
Für H und P MUST die Temperatur-Basis 0.3 sein, wenn das Budget strikt über 40 Prozent des Startbudgets liegt, und 1.0, wenn es auf oder unter dieser Schwelle liegt. Die Reservierung MUST davon unabhängig bleiben.

#### Scenario: Über dem Bedarf
- **WHEN** das Budget strikt über 40 Prozent des Startbudgets liegt und die Gruppe H oder P ist
- **THEN** ist die Temperatur-Basis 0.3

#### Scenario: Auf oder unter dem Bedarf
- **WHEN** das Budget auf oder unter 40 Prozent des Startbudgets liegt und die Gruppe H oder P ist
- **THEN** ist die Temperatur-Basis 1.0

### Requirement: Lokale Schrittweite
Beim lokalen Erzeuger MUST die Streuung `sigma0 * (0.5 + N) * (0.5 + A) * (T / 0.3)` sein. `sigma0` MUST 0.035 sein. N und A MUST die Politikwerte sein. T MUST die Temperatur-Basis der Energie-Regel sein. Beim Modellerzeuger MUST N die räumliche Streuung nicht ändern.

#### Scenario: Acetylcholin skaliert die Basis
- **WHEN** N auf 0.5 steht, T 0.3 ist und A die Politik bestimmt
- **THEN** ist die Streuung das `(0.5 + A)`-fache von 0.035

### Requirement: Modelltemperatur
Beim Modellerzeuger MUST die Temperatur für H und P `T + 0.4 * (N - 0.5)` sein, begrenzt auf 0.1 bis 1.2. N MUST der Politikwert sein. K MUST 0.3 verwenden.

#### Scenario: Noradrenalin hebt nur die Modelltemperatur
- **WHEN** die Gruppe H ist, die Basis 0.3 ist und N über 0.5 liegt
- **THEN** liegt die Modelltemperatur über 0.3
- **AND** höchstens bei 1.2

### Requirement: Neustart nach Geduld
Liegt eine Bestpackung vor und sind seit der letzten angenommenen Verbesserung mindestens `5 + round(20 * S)` Schritte vergangen, MUST der nächste Vorschlag ein Neustart sein. S MUST der Politikwert sein. Der lokale Erzeuger MUST dann eine neue Zufallslage aus dem Zufallsstrom des Laufs vorschlagen. Der Modellerzeuger MUST die bisherige Bestpackung aus dem Prompt nehmen und MUST eine seed-abhängige Zufallslage als frischen Start nennen. Danach MUST der Zähler neu beginnen.

#### Scenario: Frischer Prompt
- **WHEN** der Modellerzeuger die Geduld erreicht hat
- **THEN** enthält der Prompt die bisherige Bestpackung nicht
- **AND** er nennt eine Zufallslage

#### Scenario: Lokaler Neustart
- **WHEN** der lokale Erzeuger die Geduld erreicht hat
- **THEN** ist der Vorschlag keine kleine Verschiebung der Bestpackung

### Requirement: Verbrauchsmittel ohne Reservierungswirkung
μ MUST bei 100 starten. Nach einem Schritt MUST μ der Mittelwert der tatsächlich abgebuchten Tokens der letzten bis zu fünf Schritte sein. Eine zurückgegebene Reservierung MUST als Abbuchung 0 zählen. μ MUST die Reservierung nicht ändern. Die Reservierung MUST die Wörter des jeweiligen Prompts plus 256 bleiben.

#### Scenario: Startwert
- **WHEN** noch kein Schritt abgebucht hat
- **THEN** ist μ 100

#### Scenario: Reservierung folgt dem Prompt
- **WHEN** ein Modellschritt einen Prompt sendet
- **THEN** ist die Reservierung die Wortzahl dieses Prompts plus 256

### Requirement: D und C ohne Hebel
D und C MUST in diesem Schritt Temperatur, Streuung und Neustart nicht ändern. Ablationen einzelner Hormone MUST in diesem Schritt nicht wählbar sein.

#### Scenario: Nur D und C ändern sich
- **WHEN** zwei Politiken von H sich nur in D und C unterscheiden
- **THEN** bleiben Streuung, Temperatur und Geduld gleich

### Requirement: Vergleich der Gruppen
Ein Vergleich MUST H, P und K mit dem lokalen Erzeuger über dieselben 20 Seeds und dasselbe Startbudget ausführen. Er MUST je Gruppe Mittelwert und Streuung des besten bestätigten Held-out-Radius und der überlebten Schritte nennen, sowie den Anteil der Tode.

#### Scenario: Tabelle
- **WHEN** der Vergleich über 20 Seeds läuft
- **THEN** hat jede Gruppe einen Mittelwert und eine Streuung für Radius und überlebte Schritte
- **AND** einen Anteil der Tode
