# Spec Delta

## ADDED Requirements

### Requirement: Ein gemeinsamer Lauf
Der Server MUST höchstens einen aktuellen Lauf halten. Jedes Ereignis dieses Laufs MUST an alle verbundenen Browser gehen.

#### Scenario: Zweiter Browser kommt später
- **WHEN** ein Lauf bereits Ereignisse erzeugt hat und ein weiterer Browser verbindet
- **THEN** erhält er die bisherigen Ereignisse dieses Laufs
- **AND** danach dieselben neuen Ereignisse wie die schon verbundenen Browser

### Requirement: Steuerung gilt für den einen Lauf
Pause, Stopp und Start MUST den aktuellen Lauf steuern, unabhängig davon, welcher Browser sie sendet. Schließen einer Verbindung MUST den Lauf nicht beenden.

#### Scenario: Pause vom Zuschauer
- **WHEN** ein Browser, der den Lauf nicht gestartet hat, Pause sendet
- **THEN** hält der Lauf an der nächsten Schrittgrenze an

#### Scenario: Fenster schließt
- **WHEN** der Browser, der den Lauf gestartet hat, die Verbindung trennt
- **THEN** läuft der Versuch für die übrigen Browser weiter

### Requirement: Rolle in der Ansicht
Die Ansicht MUST zeigen, ob dieser Browser den Lauf gestartet hat oder nur zuschaut. Diese Rolle MUST nicht in der Protokolldatei stehen.

#### Scenario: Rolle
- **WHEN** ein Browser den aktuellen Lauf gestartet hat und ein anderer nur verbunden ist
- **THEN** zeigt die Ansicht dem Startenden, dass er gestartet hat
- **AND** dem anderen, dass er zuschaut
- **AND** die Protokolldatei enthält diese Rolle nicht
