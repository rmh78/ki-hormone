# Spec Delta

## ADDED Requirements

### Requirement: Stammbaum, Karte und Rangliste
Die Ansicht MUST einen Stammbaum, eine Archivkarte und eine Rangliste der Stämme zeigen. Alle drei MUST aus den Ereignissen entstehen und MUST die Leistung nicht neu bewerten. Die Rangliste MUST nach Leistung absteigend sortieren und bei Gleichstand nach der Stamm-Id aufsteigend.

#### Scenario: Zwei Stämme
- **WHEN** Ereignisse für beide Stämme und mindestens eine Archivzelle vorliegen
- **THEN** sind Baum, Karte und Rangliste gefüllt
- **AND** der Stamm mit der höheren Leistung steht oben
