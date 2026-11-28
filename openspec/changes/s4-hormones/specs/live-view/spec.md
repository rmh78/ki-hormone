# Spec Delta

## ADDED Requirements

### Requirement: Hormonverläufe
Die Ansicht MUST die fünf Zustände über die Zeit zeigen und MUST die aktive Kontrolle benennen. Die gezeichneten Werte MUST aus den Ereignissen `hormone_state` kommen.

#### Scenario: Neuer Zustand
- **WHEN** ein `hormone_state` eintrifft
- **THEN** zeigen die fünf Verläufe die Werte dieses Ereignisses
