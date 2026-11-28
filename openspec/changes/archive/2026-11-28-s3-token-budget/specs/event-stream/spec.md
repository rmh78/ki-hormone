# Spec Delta

## ADDED Requirements

### Requirement: Budget-Ereignisse
Ein Budget-Lauf MUST Kontostände über die Typen `budget_changed`, `credit_issued`, `progress_confirmed` und `agent_died` schreiben. Jedes dieser Payloads MUST den Kontostand nach der Buchung als ganze Zahl enthalten.

#### Scenario: Abbuchung
- **WHEN** Tokens abgebucht werden
- **THEN** trägt `budget_changed` den neuen Kontostand

#### Scenario: Tod
- **WHEN** das Konto 0 erreicht
- **THEN** folgt ein `agent_died` mit Kontostand 0
