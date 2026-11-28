# hormones Specification

## Purpose

Gibt dem Agenten fünf langsame Zustandsvariablen. Ohne Gruppe werden sie nur berechnet und angezeigt. In den Gruppen H, P und K steuern sie die Politik wie unten festgelegt.

## Requirements

### Requirement: Fünf langsame Zustände
Der Agent MUST die Zustände D, N, S, A und C führen. Jeder MUST im Intervall von 0 bis 1 liegen, bei 0.5 starten, sofern kein geerbter Sollwert etwas anderes sagt, und sich pro Schritt um höchstens 0.05 ändern. Dieselbe Historie MUST dieselben Verläufe ergeben.

#### Scenario: Startwerte
- **WHEN** ein Hormon-Lauf ohne geerbte Sollwerte beginnt
- **THEN** stehen D, N, S, A und C auf 0.5

#### Scenario: Ein Schritt
- **WHEN** ein Zustand sich aktualisiert
- **THEN** liegt er weiter zwischen 0 und 1
- **AND** der Abstand zum vorigen Wert ist höchstens 0.05

### Requirement: Dopamin folgt dem Vorhersagefehler
D MUST steigen, wenn der vom Prüfer angenommene Radiuszuwachs über der Vorhersage liegt, und MUST fallen, wenn er darunter liegt. Der Zuwachs MUST der positive Zuwachs dieses Schritts sein, sonst 0. Die Vorhersage MUST bei 0 starten und um 0.2 mal den Fehler nachziehen, nicht unter 0. Die Bewegung von D MUST auf 0.05 begrenzt sein.

#### Scenario: Positive Überraschung
- **WHEN** der angenommene Zuwachs größer ist als die gespeicherte Vorhersage
- **THEN** ist D danach höher als davor

#### Scenario: Enttäuschung
- **WHEN** der angenommene Zuwachs kleiner ist als die gespeicherte Vorhersage
- **THEN** ist D danach niedriger als davor

### Requirement: Noradrenalin folgt der Unsicherheit
N MUST nach einer Folge ohne vom Prüfer angenommene Verbesserung höher sein als nach einer ebenso langen Folge mit solchen Verbesserungen. Eine angenommene Verbesserung MUST N senken, eine fehlende MUST es heben.

#### Scenario: Lange Durststrecke
- **WHEN** zwanzig Schritte keine angenommene Verbesserung bringen
- **THEN** ist N höher als nach zwanzig angenommenen Verbesserungen vom selben Startwert

### Requirement: Serotonin folgt der Absicherung
sat MUST ein EMA mit Gewicht 0.05 über den Indikator einer Held-out-Auswertung sein und bei 0.5 starten. Eine Auswertung MUST den Indikator auf 1 setzen, wenn sie bestätigt, und auf 0, wenn sie nicht bestätigt. Ohne Auswertung MUST sat unverändert bleiben. S MUST sich in jedem Schritt um höchstens 0.01 in Richtung sat bewegen, ohne über sat hinaus. Die Geduld `5 + round(20 * S)` MUST im Ereignis stehen.

#### Scenario: Ohne Absicherung
- **WHEN** ein Schritt keine Held-out-Auswertung hat
- **THEN** bleibt sat unverändert
- **AND** S bewegt sich um höchstens 0.01 auf das bestehende sat zu

#### Scenario: Ohne Auswertung
- **WHEN** ein Schritt keine Held-out-Auswertung hat
- **THEN** bleibt sat unverändert
- **AND** S bewegt sich um höchstens 0.01 auf das bestehende sat zu

#### Scenario: Auswertung ohne Bestätigung
- **WHEN** der Held-out-Satz die Verbesserung nicht bestätigt
- **THEN** sinkt sat
- **AND** S bewegt sich um höchstens 0.01 darauf zu

#### Scenario: Mit Absicherung
- **WHEN** der Held-out-Satz die Verbesserung bestätigt
- **THEN** steigt sat
- **AND** S bewegt sich um höchstens 0.01 darauf zu

#### Scenario: Trockene Schritte zwischen Bestätigungen
- **WHEN** zwei bestätigte Auswertungen durch viele Schritte ohne Auswertung getrennt sind
- **THEN** sinkt S in keinem dieser Schritte

### Requirement: Acetylcholin folgt dem Fehler
A MUST steigen, wenn der Betrag des Vorhersagefehlers strikt über dem Fehler-EMA liegt, und sonst fallen. Das EMA MUST bei 0 starten, Gewicht 0.1 haben und erst nach dem Vergleich nachziehen.

#### Scenario: Große Fehler
- **WHEN** der Betrag des Fehlers über dem bisherigen EMA liegt
- **THEN** ist A danach höher als davor

#### Scenario: Kleine Fehler
- **WHEN** der Betrag des Fehlers nicht über dem bisherigen EMA liegt
- **THEN** ist A danach niedriger als davor

### Requirement: Cortisol folgt Belastung
C MUST um 0.03 steigen, wenn das Budget nach Kosten und Nahrung unter dem Stand am Ende des vorigen Schritts liegt oder der Prüfer keine Verbesserung annimmt. Beide Auslöser MUST zusammen nur ein plus 0.03 ergeben. C MUST um 0.03 fallen, wenn der Held-out-Satz bestätigt. Liegt das Budget strikt unter 40 Prozent des Startbudgets, MUST zusätzlich 0.02 dazukommen. Die Summe MUST auf plus oder minus 0.05 begrenzt sein.

#### Scenario: Zwei Auslöser, ein Anstieg
- **WHEN** das Budget fällt und der Prüfer keine Verbesserung annimmt
- **THEN** steigt C um 0.03 und nicht um 0.06

#### Scenario: Entwarnung
- **WHEN** der Held-out-Satz bestätigt und das Budget nicht fällt und über der Schwelle liegt
- **THEN** fällt C um 0.03

#### Scenario: Unter dem Bedarf
- **WHEN** das Budget nach dem Schritt strikt unter 40 Prozent des Startbudgets liegt
- **THEN** enthält die Änderung von C zusätzlich 0.02

### Requirement: Keine Wirkung auf Vorschläge
Ein Lauf ohne Gruppe MUST die Temperatur, die Streuung, die Neustarts und die vorgeschlagenen Mittelpunkte nicht aus den Hormonwerten ändern. Die Geduld MUST nur geloggt werden.

#### Scenario: Gleicher Vorschlag
- **WHEN** ein Lauf ohne Gruppe Hormone fortschreibt
- **THEN** bleiben Temperatur und vorgeschlagene Mittelpunkte die des Erzeugers
- **AND** die Geduld steht nur im Ereignis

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
Der Gruppenvergleich MUST die Konfigurationen Knappheit und Referenz mit dem lokalen Erzeuger ausführen. Beide MUST n=5, die Seeds 0 bis 99 und in H, P und K dieselben Seeds nutzen.

#### Scenario: Tabelle
- **WHEN** der Vergleich läuft
- **THEN** entstehen die Tabellen Knappheit und Referenz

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
