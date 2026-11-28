# Spec Delta

## ADDED Requirements

### Requirement: Budgetverlauf
Die Ansicht MUST den Kontostand über die Ereignisse als Kurve zeigen. Ein Punkt der Kurve MUST dem Kontostand im zugehörigen Ereignis gleichen.

#### Scenario: Nach einer Buchung
- **WHEN** ein `budget_changed` eintrifft
- **THEN** zeigt die Kurve den darin genannten Kontostand
