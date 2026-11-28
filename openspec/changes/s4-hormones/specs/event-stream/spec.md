# Spec Delta

## ADDED Requirements

### Requirement: Ereignis hormone_state
Nach jedem Schritt einer Hormon-Bedingung MUST ein Ereignis `hormone_state` die Werte D, N, S, A und C und die Politik-Temperatur enthalten.

#### Scenario: Nach einem Schritt
- **WHEN** ein Hormon-Schritt geprüft wurde
- **THEN** nennt `hormone_state` alle fünf Zustände und die Temperatur
