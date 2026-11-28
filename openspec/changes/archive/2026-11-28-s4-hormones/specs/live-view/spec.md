# Spec Delta

## ADDED Requirements

### Requirement: Hormonverläufe
Die Ansicht MUST die fünf Zustände als beschriftete Kurven mit Legende zeigen. Die gezeichneten Werte MUST aus `hormone_state` kommen. Die Geduld MUST als Text daneben stehen. Die Seite MUST bei 1440 mal 900 und 1280 mal 800 ohne Scrollen bleiben.

#### Scenario: Neuer Zustand
- **WHEN** ein `hormone_state` eintrifft
- **THEN** zeigen die fünf Kurven die Werte D, N, S, A und C dieses Ereignisses
- **AND** die Legende benennt sie
