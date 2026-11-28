# Spec Delta

## MODIFIED Requirements

### Requirement: Serotonin folgt der Absicherung
sat MUST ein EMA mit Gewicht 0.05 über den Indikator einer Held-out-Auswertung sein und bei 0.5 starten. Eine Auswertung MUST den Indikator auf 1 setzen, wenn sie bestätigt, und auf 0, wenn sie nicht bestätigt. Ohne Auswertung MUST sat unverändert bleiben. S MUST sich in jedem Schritt um höchstens 0.01 in Richtung sat bewegen, ohne über sat hinaus. Die Geduld `5 + round(20 * S)` MUST im Ereignis stehen.

#### Scenario: Ohne Absicherung
- **WHEN** ein Schritt keine Held-out-Auswertung hat
- **THEN** bleibt sat unverändert
- **AND** S bewegt sich um höchstens 0.01 auf das bestehende sat zu

#### Scenario: Ohne Auswertung
- **WHEN** ein Schritt keine Held-out-Auswertung hat
- **THEN** bleibt sat unverändert
- **AND** S bewegt sich um höchstens 0.01 auf das bestehende sat zu

#### Scenario: Auswertung ohne Bestätigung
- **WHEN** der Held-out-Satz die Verbesserung nicht bestätigt
- **THEN** sinkt sat
- **AND** S bewegt sich um höchstens 0.01 darauf zu

#### Scenario: Mit Absicherung
- **WHEN** der Held-out-Satz die Verbesserung bestätigt
- **THEN** steigt sat
- **AND** S bewegt sich um höchstens 0.01 darauf zu

#### Scenario: Trockene Schritte zwischen Bestätigungen
- **WHEN** zwei bestätigte Auswertungen durch viele Schritte ohne Auswertung getrennt sind
- **THEN** sinkt S in keinem dieser Schritte
