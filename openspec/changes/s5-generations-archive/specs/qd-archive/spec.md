# Spec Delta

## Purpose

Behält vielfältige Packungen in einem MAP-Elites-Archiv. In jede Zelle kommt nur die Lage mit dem höchsten vom Prüfer bestätigten Radius.

## ADDED Requirements

### Requirement: Eine Elite je Zelle
Eine Zelle MUST durch n und zwei Schwerpunkt-Klassen bestimmt sein. Jede Klasse MUST `[0, 1]` in 8 gleiche Teile teilen, Index `min(7, floor(Koordinate * 8))`. Eine Zelle MUST höchstens eine Lage speichern.

#### Scenario: Schwerpunkt-Klasse
- **WHEN** der Schwerpunkt bei 0.99 liegt
- **THEN** ist die Klasse 7

#### Scenario: Leere Zelle
- **WHEN** noch keine Lage in der Zelle liegt
- **THEN** nimmt die Zelle die erste gültige Lage auf

### Requirement: Ersatz nur durch den Prüfer
Eine neue Lage MUST den Elite nur ersetzen, wenn der Prüfer sie für gültig hält und ihr Radius den bisherigen um mehr als `1e-9` übersteigt. Eine schlechtere oder ungültige Lage MUST den Elite unverändert lassen.

#### Scenario: Besserer Radius
- **WHEN** der Prüfer für dieselbe Zelle einen größeren gültigen Radius meldet
- **THEN** wird diese Lage der Elite

#### Scenario: Schlechtere Lage
- **WHEN** der gemeldete Radius nicht größer ist
- **THEN** bleibt der bisherige Elite
