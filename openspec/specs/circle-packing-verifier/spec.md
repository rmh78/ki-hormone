# circle-packing-verifier Specification

## Purpose

Prüft eine Lage gleich großer Kreise im Einheitsquadrat und liefert Radius, Gültigkeit und die Größe jeder Verletzung. Nur dieses Urteil zählt als Fortschritt.

## Requirements

### Requirement: Erreichter gemeinsamer Radius
Der Prüfer MUST den größten gemeinsamen Radius als Minimum der Randabstände aller Mittelpunkte und der halben paarweisen Abstände berechnen. Ein Mittelpunkt außerhalb des Quadrats MUST diesen Radius negativ machen.

#### Scenario: Vierer-Gitter
- **WHEN** die Mittelpunkte (0.25, 0.25), (0.25, 0.75), (0.75, 0.25) und (0.75, 0.75) geprüft werden
- **THEN** ist der erreichte Radius 0.25

#### Scenario: Mittelpunkt außerhalb
- **WHEN** ein Mittelpunkt eine negative Koordinate hat und die übrigen Abstände größer sind
- **THEN** ist der erreichte Radius negativ

### Requirement: Gültigkeit
Der Prüfer MUST eine Lage genau dann als gültig melden, wenn der erreichte Radius größer oder gleich der negativen festen Toleranz ist.

#### Scenario: Berührung der Kante
- **WHEN** ein Mittelpunkt genau auf dem Rand liegt und kein Paar sich näher kommt
- **THEN** ist der erreichte Radius 0
- **AND** die Lage ist gültig

#### Scenario: Deutlich außerhalb
- **WHEN** der erreichte Radius kleiner als die negative Toleranz ist
- **THEN** ist die Lage ungültig

### Requirement: Überlappungen mit Fehlergröße
Gegen einen Referenzradius r MUST ein Paar genau dann überlappen, wenn sein Abstand kleiner als 2r minus Toleranz ist. Die Fehlergröße MUST 2r minus den Abstand betragen. Ohne Referenzradius MUST der Prüfer das Maximum aus erreichtem Radius und 0 verwenden.

#### Scenario: Exakte Berührung
- **WHEN** der Abstand zweier Mittelpunkte genau 2r ist
- **THEN** enthält das Urteil keine Überlappung für dieses Paar

#### Scenario: Echte Überlappung
- **WHEN** der Abstand zweier Mittelpunkte kleiner als 2r minus Toleranz ist
- **THEN** enthält das Urteil dieses Paar
- **AND** die Fehlergröße ist 2r minus den Abstand

### Requirement: Randverletzungen mit Fehlergröße
Gegen einen Referenzradius r MUST eine Kante eines Mittelpunkts genau dann verletzt sein, wenn der Abstand zu dieser Kante kleiner als r minus Toleranz ist. Die Fehlergröße MUST r minus diesen Abstand betragen. Der Kantenname MUST einer von `left`, `right`, `bottom` und `top` sein.

#### Scenario: Kreis liegt innen
- **WHEN** jeder Randabstand mindestens r ist
- **THEN** enthält das Urteil keine Randverletzung

#### Scenario: Kreis ragt hinaus
- **WHEN** der Abstand eines Mittelpunkts zu einer Kante kleiner als r minus Toleranz ist
- **THEN** enthält das Urteil diese Kante
- **AND** die Fehlergröße ist r minus den Abstand

### Requirement: Feste Toleranz und stabile Ordnung
Die Toleranz MUST 1e-9 sein. Dieselbe Eingabe MUST dasselbe Urteil ergeben. Überlappungen MUST nach erstem und dann zweitem Index steigen. Randverletzungen MUST nach Index und dann in der Reihenfolge `left`, `right`, `bottom`, `top` stehen.

#### Scenario: Wiederholter Aufruf
- **WHEN** dieselbe Lage zweimal geprüft wird
- **THEN** sind Gültigkeit, Radius und beide Verletzungslisten gleich

#### Scenario: Unterhalb der Toleranz
- **WHEN** eine Verletzung kleiner oder gleich der Toleranz wäre
- **THEN** fehlt sie in der Liste

### Requirement: Ablehnung ungültiger Eingaben
Der Prüfer MUST die Eingabe ablehnen, wenn n keine ganze Zahl ab 1 ist, die Liste nicht genau n endliche Mittelpunkte enthält oder eine Koordinate nicht endlich ist. Er MUST dann keinen Radius liefern.

#### Scenario: Falsche Anzahl
- **WHEN** n nicht der Länge der Mittelpunktliste entspricht
- **THEN** wird die Eingabe abgelehnt
- **AND** es gibt keinen erreichten Radius

#### Scenario: Unendliche Koordinate
- **WHEN** eine Koordinate nicht endlich ist
- **THEN** wird die Eingabe abgelehnt

### Requirement: Bereich von n
Der Prüfer MUST jedes ganze n von 1 bis 30 annehmen.

#### Scenario: Unteres und oberes Ende
- **WHEN** eine endliche Lage mit n gleich 1 und eine mit n gleich 30 geprüft wird
- **THEN** liefert jeder Aufruf ein Urteil mit diesem n

### Requirement: Alleiniger Fortschrittsrichter
Fortschritt MUST allein daraus folgen, dass der Prüfer einen größeren gültigen Radius feststellt. Ein Mensch oder ein Sprachmodell MUST dabei kein Güteurteil abgeben.

#### Scenario: Größerer gültiger Radius
- **WHEN** eine neue gültige Lage einen Radius über der bisherigen Bestmarke plus Toleranz erreicht
- **THEN** gilt sie als Verbesserung

#### Scenario: Kein externes Urteil
- **WHEN** eine Lage geometrisch schlechter ist
- **THEN** wird sie nicht zur Bestmarke, auch wenn ein anderes Urteil sie bevorzugt
