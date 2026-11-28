# Spec Delta

## ADDED Requirements

### Requirement: Ereignis agent_action
Ein Modellschritt MUST ein Ereignis vom Typ `agent_action` schreiben. Das Payload MUST den Modellnamen und den Ausgang `ok` oder `error` enthalten. Es MUST keine Hormonfelder enthalten.

#### Scenario: Gelungener Schritt
- **WHEN** das Modell eine verwendbare Lage liefert
- **THEN** trägt `agent_action` den Modellnamen und den Ausgang `ok`

#### Scenario: Fehlgeschlagener Schritt
- **WHEN** die Antwort nach dem Wiederholungsversuch unbrauchbar ist
- **THEN** trägt `agent_action` den Ausgang `error`
