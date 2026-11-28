# Spec Delta

## MODIFIED Requirements

### Requirement: Anbieter und Tokenverbrauch
Die Ansicht MUST nach einem Modellschritt Anbieter, Modell, bisher verbrauchte Tokens und das verbleibende Tageslimit zeigen. Platzhalter-Grenzen MUST als Platzhalter gekennzeichnet sein. Ein Fehlerdetail MUST sichtbar sein. Die Zahlen MUST aus den Ereignissen kommen.

#### Scenario: Modellschritt
- **WHEN** ein `agent_action` mit Anbieter, Modell, Tokenzahl und Restgrenzen eintrifft
- **THEN** zeigt die Ansicht diese vier Angaben

#### Scenario: Platzhalter
- **WHEN** das Ereignis `limits_are_placeholders` wahr setzt
- **THEN** ist die Kennzeichnung Platzhalter sichtbar

#### Scenario: Fehlerdetail
- **WHEN** ein `agent_action` ein `detail` trägt
- **THEN** zeigt die Ansicht diesen Text
