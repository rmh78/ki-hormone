# Spec Delta

## MODIFIED Requirements

### Requirement: Gruppe im Start
Ein Lauf mit Gruppe MUST in `run_started` diese Gruppe nennen. H, P, K, H2, P2, HN, HA und HS MUST erlaubt sein.

#### Scenario: Start mit Gruppe
- **WHEN** ein Lauf mit Gruppe P beginnt
- **THEN** nennt `run_started` die Gruppe P

## ADDED Requirements

### Requirement: Neustart im Zustand
Ein `hormone_state` MUST `restart` tragen. Der Wert MUST wahr sein, wenn dieser Schritt ein Geduld-Neustart war, und sonst falsch.

#### Scenario: Ausgelöst
- **WHEN** die Geduld einen Neustart auslöst
- **THEN** ist `restart` wahr

#### Scenario: Nicht ausgelöst
- **WHEN** der Schritt kein Geduld-Neustart ist
- **THEN** ist `restart` falsch
