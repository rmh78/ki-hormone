# Spec Delta

## ADDED Requirements

### Requirement: Ereignis agent_action
Ein Modellschritt MUST ein Ereignis vom Typ `agent_action` schreiben. Das Payload MUST Anbieter, Modellnamen, Ausgang `ok` oder `error`, die Kennzeichnung `limits_are_placeholders` und, wenn die Antwort sie liefert, `totalTokenCount` enthalten. Es MUST keinen API-Schlüssel und keine Hormonfelder enthalten.

#### Scenario: Gelungener Schritt
- **WHEN** das Modell eine verwendbare Lage liefert und `totalTokenCount` 120 meldet
- **THEN** trägt `agent_action` Anbieter, Modellnamen, Ausgang `ok` und die Tokenzahl 120

#### Scenario: Fehlgeschlagener Schritt
- **WHEN** die Antwort nach dem Wiederholungsversuch unbrauchbar ist
- **THEN** trägt `agent_action` den Ausgang `error`
- **AND** das Payload enthält keinen Schlüssel
