# Spec Delta

## Purpose

Gibt dem Agenten fünf langsame Zustandsvariablen und eine Energie-Regel. Kontrollläufe trennen die Wirkung der Hormone von der des Budgets.

## ADDED Requirements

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
D MUST steigen, wenn der geprüfte Radiuszuwachs über der gespeicherten Vorhersage liegt, und MUST fallen, wenn er darunter liegt.

#### Scenario: Positive Überraschung
- **WHEN** der geprüfte Zuwachs größer ist als die gespeicherte Vorhersage
- **THEN** ist D danach höher als davor

### Requirement: Noradrenalin hebt die Exploration
N MUST nach einer Folge ohne Verbesserung höher sein als nach einer ebenso langen Folge mit Verbesserungen. Die Streuung der Vorschläge MUST mit N steigen.

#### Scenario: Lange Durststrecke
- **WHEN** zwanzig Schritte keine Verbesserung bringen
- **THEN** ist N höher als nach zwanzig Verbesserungen vom selben Startwert

### Requirement: Serotonin verlängert die Geduld
S MUST die Zahl der Schritte erhöhen, die eine lokale Suche bis zu einem Zufallsneustart durchhält.

#### Scenario: Geduld
- **WHEN** S bei 1 statt bei 0 liegt
- **THEN** dauert die lokale Suche mehr Schritte bis zu einem Zufallsneustart

### Requirement: Acetylcholin skaliert die Anpassung
A MUST steigen, wenn die jüngeren Vorhersagefehler über ihrem gleitenden Mittel liegen, und MUST die Schrittweite der Anpassung skalieren.

#### Scenario: Große Fehler
- **WHEN** die jüngeren absoluten Vorhersagefehler über ihrem Mittel liegen
- **THEN** ist A höher als nach einer Folge kleiner Fehler

### Requirement: Cortisol folgt Belastung
C MUST steigen, wenn das Budget fällt oder ein Schritt keine Verbesserung bringt, und MUST nach einer bestätigten Verbesserung fallen.

#### Scenario: Fehlschlag
- **WHEN** ein Schritt keine Verbesserung bringt
- **THEN** ist C danach höher als davor

### Requirement: Energie-Regel
R MUST 40 Prozent des Startbudgets sein. Liegt das Budget über R, MUST die Politik-Temperatur 0.3 sein. Liegt es auf R oder darunter, MUST sie 1.0 sein. Über einen Horizont von 50 Schritten MUST der erwartete Tokenverbrauch in beiden Lagen gleich sein, wenn der mittlere Schrittverbrauch gleich ist. Die Streuung der vorgeschlagenen Verschiebungen MUST bei Temperatur 1.0 höher sein als bei 0.3.

#### Scenario: Über dem Bedarf
- **WHEN** das Budget größer als 0.40 mal das Startbudget ist
- **THEN** ist die Politik-Temperatur 0.3

#### Scenario: Auf dem Bedarf
- **WHEN** das Budget genau 0.40 mal das Startbudget ist
- **THEN** ist die Politik-Temperatur 1.0

#### Scenario: Gleicher Erwartungswert
- **WHEN** beide Temperaturen denselben mittleren Schrittverbrauch μ haben
- **THEN** ist der erwartete Verbrauch über 50 Schritte in beiden Fällen 50μ
- **AND** die räumliche Streuung ist bei 1.0 größer

### Requirement: Kontrollbedingungen
Eine volle Bedingung MUST Hormone und Energie-Regel in die Politik geben. Placebo MUST die Hormone fortschreiben und anzeigen, sie aber nicht in die Vorschläge geben, und MUST die Energie-Regel behalten. Eine Ablation MUST das genannte Hormon auf 0.5 halten und aus der Politik nehmen, die anderen Hormone MUST weiter wirken. Die Variante ohne Zustandsabhängigkeit MUST die Temperatur auf 0.3 festsetzen und MUST weder Hormone noch die Energie-Regel in die Politik geben.

#### Scenario: Placebo gleicher Seed
- **WHEN** ein Placebo-Lauf und ein Lauf, der Hormone nie liest, denselben Seed und dieselbe Energie-Regel nutzen
- **THEN** sind die vorgeschlagenen Mittelpunkte gleich
- **AND** der Placebo-Lauf schreibt trotzdem Hormonwerte

#### Scenario: Ablation von N
- **WHEN** N abladiert ist
- **THEN** bleibt N auf 0.5
- **AND** D, S, A und C dürfen sich weiter ändern

#### Scenario: Ohne Zustandsabhängigkeit
- **WHEN** diese Variante läuft und das Budget unter R fällt
- **THEN** bleibt die Temperatur 0.3
