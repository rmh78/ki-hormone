# Spec Delta

## Purpose

Organisiert Agenten in Familien und Stämmen. Nach dem Tod bleibt das Archiv, der Innenzustand nicht, und die Leistung bestimmt den Anteil an der nächsten Generation.

## ADDED Requirements

### Requirement: Hierarchie
Ein Agent MUST zu genau einer Familie gehören und eine Familie MUST zu genau einem Stamm gehören. Ein Lauf MUST genau zwei Stämme verwenden. Eine andere Anzahl MUST den Lauf am Start ablehnen.

#### Scenario: Zwei Stämme
- **WHEN** ein Generationenlauf mit zwei Stämmen startet
- **THEN** hat jeder Agent genau eine Familie in einem der beiden Stämme

#### Scenario: Drei Stämme
- **WHEN** ein Start drei Stämme verlangt
- **THEN** beginnt kein Lauf

### Requirement: Tod vererbt das Archiv
Beim Tod MUST der Nachkomme eine Kopie des Archivs erhalten. Hormone, Tokenbudget, Vorhersage und offene Kredite MUST auf den Start zurückgesetzt werden und MUST nicht aus dem Elternteil übernommen werden.

#### Scenario: Nach dem Tod
- **WHEN** ein Agent mit gefülltem Archiv und gesunkenem Budget stirbt
- **THEN** hat der Nachkomme dieselben Eliten
- **AND** Budget, Vorhersage und Kredite sind nicht die des Elternteils

### Requirement: Sollwerte mutieren mit 5 Prozent
Die vererbten Sollwerte MUST die fünf Hormon-Startwerte und der Risikoanteil sein. Jeder MUST mit `(1 + ε)` multipliziert werden, wobei `ε` normalverteilt mit Mittel 0 und Standardabweichung 0.05 ist. Hormon-Startwerte MUST danach auf `[0, 1]` und der Risikoanteil auf `[0.05, 0.95]` liegen.

#### Scenario: Mutation bleibt begrenzt
- **WHEN** ein Sollwert mutiert
- **THEN** liegt ein Hormon-Startwert danach zwischen 0 und 1
- **AND** die relative Streuung von `ε` hat die Standardabweichung 0.05

### Requirement: Anteil und Untergrenze
Die Leistung eines Stamms MUST der höchste vom Prüfer bestätigte Radius seiner Agenten in der Generation sein. Der Anteil an der nächsten Generation MUST proportional zu dieser Leistung sein. Bei zwei Leistungen 0 MUST jeder Stamm die Hälfte bekommen. Liegt ein Rohanteil unter 20 Prozent, MUST er auf 20 Prozent gesetzt werden und der andere auf 80 Prozent.

#### Scenario: Ungleiche Leistung
- **WHEN** die Leistungen 3 und 1 sind
- **THEN** sind die Rohanteile 0.75 und 0.25

#### Scenario: Unter der Grenze
- **WHEN** die Rohanteile 0.95 und 0.05 sind
- **THEN** werden die Anteile 0.80 und 0.20

### Requirement: Fünf Prozent Migration
Die Zahl der Migranten MUST `floor(Generationsgröße * 0.05 + 0.5)` sein. Diese letzten Agenten der neuen Generation MUST den Stamm wechseln, den die Anteilsregel ihnen gegeben hat. Ein Migrant MUST in die Familie `migrant` des Zielstamms wechseln.

#### Scenario: Größe 20
- **WHEN** die nächste Generation 20 Agenten hat
- **THEN** wechselt genau ein Agent den Stamm

#### Scenario: Größe 8
- **WHEN** die Voreinstellung von 8 Agenten gilt
- **THEN** ist die Migrantenzahl 0

### Requirement: Vorgesehene Stammquellen
Die zwei Stämme MUST konfigurierbare Quellen haben. Ungesetzt MUST der erste Stamm Groq mit `openai/gpt-oss-20b` und der zweite Stamm Gemini Free Tier sein. Dieser Schritt MUST für Gemini keinen API-Aufruf, kein Limit und keinen Schlüssel festlegen.

#### Scenario: Voreingestellte Paarung
- **WHEN** ein Generationenlauf ohne gesetzte Stammquellen startet
- **THEN** heißen die Quellen Groq mit `openai/gpt-oss-20b` und Gemini Free Tier
- **AND** es geht keine Anfrage an Gemini hinaus
