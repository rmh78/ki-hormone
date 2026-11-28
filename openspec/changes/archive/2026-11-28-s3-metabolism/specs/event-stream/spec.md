# Spec Delta

## MODIFIED Requirements

### Requirement: Reservierte spätere Typen
Die folgenden Typnamen MUST als später erzeugte Typen erlaubt sein und MUST von Schritt 1 nicht selbst erzeugt werden: `agent_action`, `budget_changed`, `credit_issued`, `progress_confirmed`, `holdout_checked`, `agent_died`, `hormone_state`, `birth`, `death`, `migration`, `family_update`, `tribe_update`, `archive_cell_updated`.

#### Scenario: Reservierter Typ wird durchgereicht
- **WHEN** ein Test eines dieser Typen in den Strom schreibt
- **THEN** akzeptiert der Strom ihn
- **AND** ein normaler Schritt-1-Lauf erzeugt ihn nicht

### Requirement: Budget-Ereignisse
Ein Budget-Lauf MUST Kontostände über `budget_changed`, `credit_issued`, `progress_confirmed`, `holdout_checked` und `agent_died` schreiben. Jedes dieser Payloads MUST den Kontostand nach der Buchung als ganze Zahl enthalten.

#### Scenario: Abbuchung
- **WHEN** Tokens abgebucht werden
- **THEN** trägt `budget_changed` den neuen Kontostand

#### Scenario: Tod
- **WHEN** der Agent stirbt
- **THEN** trägt `agent_died` den Kontostand in diesem Moment
