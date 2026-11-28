# Spec Delta

## MODIFIED Requirements

### Requirement: Budgetverlauf
Die Budgetkurve MUST die Achse auf die sichtbaren Kontostände skalieren und MUST kein interaktives Zoom haben. Nulllinie und Startbudget MUST als beschriftete Linien erscheinen, wenn sie im Achsenbereich liegen, und MUST beide in der Legende stehen. Ein Punkt MUST dem Kontostand im Ereignis gleichen.

#### Scenario: Schmaler Bereich
- **WHEN** die Kontostände nah beieinander und weit über 0 liegen
- **THEN** beginnt die Achse nicht bei 0
- **AND** die Legende nennt Tod und Startbudget

#### Scenario: Nach einer Buchung
- **WHEN** ein `budget_changed` eintrifft
- **THEN** zeigt die Kurve den darin genannten Kontostand

## ADDED Requirements

### Requirement: Held-out in der Ansicht
Die Ansicht MUST die drei Held-out-Radien und die Entscheidung zeigen, sobald ein `holdout_checked` vorliegt.

#### Scenario: Entscheidung sichtbar
- **WHEN** ein `holdout_checked` eintrifft
- **THEN** zeigt die Ansicht die drei Radien und ob der Anteil bestätigt oder verfallen ist
