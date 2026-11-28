# Spec Delta

## MODIFIED Requirements

### Requirement: Einnahme nur für bestätigten Fortschritt
Eine Einnahme MUST nur entstehen, wenn der Prüfer einen gültigen Radius meldet, der die letzte bestätigte Bestmarke um mehr als die Toleranz übersteigt. Die Belohnung MUST `floor(delta_r * tokens_per_unit)` Tokens sein. `tokens_per_unit` MUST voreingestellt 10000 sein. Ein Mensch oder das Sprachmodell MUST den Betrag nicht festlegen. In einem Lauf mit Regimen MUST diese Bestmarke beim Wechsel der Radius derselben Mittelpunkte im neuen Regime sein.

#### Scenario: Radiuszuwachs
- **WHEN** der bestätigte Radius um 0.01 steigt und `tokens_per_unit` 10000 ist
- **THEN** beträgt die Belohnung 100 Tokens

#### Scenario: Kein Zuwachs
- **WHEN** der Prüfer keine Verbesserung meldet
- **THEN** bleibt die Einnahme 0

### Requirement: Held-out-Satz
Der Held-out-Satz MUST aus drei Aufgaben mit den Seeds 1000003, 1000004 und 1000005 bestehen. Jede MUST `n` Punkte wie der Zufallserzeuger ziehen. Diese Punkte MUST im Prompt fehlen. Der ausstehende Anteil MUST nur ausgezahlt werden, wenn der Kandidatenradius größer ist als der größte Held-out-Radius. Sonst MUST er verfallen. `holdout_checked` MUST die drei Radien, den Kandidatenradius und die Entscheidung tragen. In einem Lauf mit Regimen MUST beide Radien im aktuellen Regime gemessen werden.

#### Scenario: Bestätigt
- **WHEN** der Kandidatenradius den größten Held-out-Radius übertrifft
- **THEN** wird der ausstehende Anteil gutgeschrieben

#### Scenario: Verfallen
- **WHEN** der Kandidatenradius den größten Held-out-Radius nicht übertrifft
- **THEN** verfällt der ausstehende Anteil
- **AND** der Sofortanteil bleibt
