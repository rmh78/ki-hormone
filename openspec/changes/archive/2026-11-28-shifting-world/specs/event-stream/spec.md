# Spec Delta

## ADDED Requirements

### Requirement: Wechsel im Protokoll
Ein Lauf mit Regimen MUST bei jedem erreichten Wechsel `regime_changed` schreiben. Das Ereignis MUST den Schritt, das neue Regime, den Radius davor und den neu bewerteten Radius tragen. Ein `hormone_state` MUST zusätzlich den Schritt und den Bestwert am Ende des Schritts tragen.

#### Scenario: Wechsel
- **WHEN** ein Wechsel eine Bestlage trifft
- **THEN** nennt `regime_changed` den alten und den neuen Radius

#### Scenario: Schritt im Zustand
- **WHEN** ein `hormone_state` nach einem ausgeführten Schritt geschrieben wird
- **THEN** trägt es die Schrittnummer und den Bestwert
