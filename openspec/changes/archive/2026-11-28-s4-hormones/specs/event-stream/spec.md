# Spec Delta

## ADDED Requirements

### Requirement: Ereignis hormone_state
Nach jedem ausgeführten Schritt eines Budget-Laufs MUST ein `hormone_state` die Werte D, N, S, A, C, sat, die Geduld und die tatsächlich verwendete Temperatur enthalten. Ein Lauf ohne Budget MUST dieses Ereignis nicht schreiben.

#### Scenario: Nach einem Schritt
- **WHEN** ein Budget-Schritt ausgeführt wurde
- **THEN** nennt `hormone_state` D, N, S, A, C, sat und die Geduld

#### Scenario: Schritt 1
- **WHEN** ein Lauf ohne Budget endet
- **THEN** enthält das Protokoll kein `hormone_state`
