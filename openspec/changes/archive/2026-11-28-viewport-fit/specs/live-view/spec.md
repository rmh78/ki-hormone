# Spec Delta

## ADDED Requirements

### Requirement: Eine Bildschirmseite
Die Live-Ansicht MUST bei 1440×900 und bei 1280×800 ohne Scrollen der Seite auskommen. Packung, Kurve, Ereignisliste, Anbieter, Tokens, Meldung und Steuerung MUST gleichzeitig sichtbar sein. Die Ereignisliste MUST in ihrem Feld scrollen, wenn sie länger ist als das Feld.

#### Scenario: Vollbild
- **WHEN** die Ansicht 1440 mal 900 oder 1280 mal 800 Bildpunkte hat
- **THEN** hat die Seite keinen Scrollbalken
- **AND** Packung, Kurve, Ereignisse, Anbieter, Tokens und Steuerung sind sichtbar

#### Scenario: Lange Ereignisliste
- **WHEN** mehr Ereignisse vorliegen, als das Ereignisfeld fasst
- **THEN** scrollt die Liste in ihrem Feld
- **AND** die Seite bleibt ohne Scrollbalken

### Requirement: Zweite Kurve daneben
Eine weitere Kurve im Kurvenfeld MUST neben der Radiuskurve stehen und MUST die Seite nicht verlängern.

#### Scenario: Zwei Kurven
- **WHEN** das Kurvenfeld zwei Kurven enthält
- **THEN** stehen beide nebeneinander
- **AND** die Seite hat keinen Scrollbalken
