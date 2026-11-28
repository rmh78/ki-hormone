# Spec Delta

## ADDED Requirements

### Requirement: Wechsel als Linie
Die Ansicht MUST jeden Wechsel als senkrechte Linie in der Radiuskurve, der Budgetkurve und der Hormonkurve zeichnen. Die Linie MUST in den bestehenden Flächen liegen. Die Seite MUST dafür kein neues Element bekommen und MUST bei 1440 mal 900 und bei 1280 mal 800 ohne Scrollen bleiben.

#### Scenario: Linie
- **WHEN** ein `regime_changed` mit Schritt eintrifft
- **THEN** kann die Radiuskurve diesen Schritt als senkrechte Linie zeichnen
- **AND** der Bestwert in der Kurve ist der neu bewertete Radius

#### Scenario: Kein neues Element
- **WHEN** die Seite einen Wechsel darstellen kann
- **THEN** bleiben die drei vorhandenen Zeichenflächen die einzigen Kurvenflächen
