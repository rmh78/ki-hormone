# hormones Specification

## Purpose

Gibt dem Agenten fünf langsame Zustandsvariablen. In diesem Schritt werden sie berechnet, geloggt und angezeigt. Sie ändern die Vorschläge nicht.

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
Die Hormonwerte MUST die Temperatur, die Streuung, die Neustarts und die vorgeschlagenen Mittelpunkte in diesem Schritt nicht ändern. Die Geduld MUST nur geloggt werden.

#### Scenario: Gleicher Vorschlag
- **WHEN** ein Lauf Hormone fortschreibt
- **THEN** bleiben Temperatur und vorgeschlagene Mittelpunkte die des Erzeugers
- **AND** die Geduld steht nur im Ereignis
