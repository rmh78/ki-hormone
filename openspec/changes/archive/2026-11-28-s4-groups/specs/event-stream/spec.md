# Spec Delta

## MODIFIED Requirements

### Requirement: Ereignis hormone_state
Nach jedem ausgeführten Schritt eines Budget-Laufs MUST ein `hormone_state` die Werte D, N, S, A, C, sat, die Geduld, die tatsächlich verwendete Temperatur und μ enthalten. Ein Lauf ohne Budget MUST dieses Ereignis nicht schreiben.

#### Scenario: Nach einem Schritt
- **WHEN** ein Budget-Schritt ausgeführt wurde
- **THEN** nennt `hormone_state` D, N, S, A, C, sat und die Geduld

#### Scenario: Schritt 1
- **WHEN** ein Lauf ohne Budget endet
- **THEN** enthält das Protokoll kein `hormone_state`

#### Scenario: Verbrauchsmittel
- **WHEN** ein `hormone_state` geschrieben wird
- **THEN** trägt es μ

## ADDED Requirements

### Requirement: Gruppe im Start
Ein Lauf mit Gruppe MUST in `run_started` die Gruppe H, P oder K nennen.

#### Scenario: Start mit Gruppe
- **WHEN** ein Lauf mit Gruppe P beginnt
- **THEN** nennt `run_started` die Gruppe P
