# Spec Delta

## MODIFIED Requirements

### Requirement: Gruppe im Start
Ein Lauf mit Gruppe MUST in `run_started` diese Gruppe nennen. H, P, K, H2, P2, HN, HA, HS, K01, K02, K03, K05, K07, K10, A1 und A2 MUST erlaubt sein.

#### Scenario: Start mit Gruppe
- **WHEN** ein Lauf mit Gruppe P beginnt
- **THEN** nennt `run_started` die Gruppe P
