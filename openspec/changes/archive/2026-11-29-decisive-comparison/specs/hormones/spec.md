# Spec Delta

## ADDED Requirements

### Requirement: Gegner ohne Hormone
Der Vergleich MUST die Gruppen H, P, die festen Temperaturen 0.1, 0.2, 0.3, 0.5, 0.7 und 1.0, A1, A2, H−N, H−A und H−S enthalten. A1 MUST bei Erfolg die Temperatur mit 1.5 multiplizieren und sonst mit 1.5 hoch −1/4, innerhalb von 0.1 bis 1.2, Start 0.5. A2 MUST UCB1 auf 0.2, 0.5 und 0.9 sein. Die Belohnung MUST der angenommene Radiuszuwachs sein, sonst 0. Jeder Arm MUST einmal zuerst gezogen werden. Die Energie-Regel MUST aus sein. H und die Ablationen MUST die Basis 0.45 nutzen.

#### Scenario: Erster Zug
- **WHEN** A2 noch keinen Arm bewertet hat
- **THEN** zieht es die Arme 0.2, 0.5 und 0.9 in dieser Reihenfolge

### Requirement: Vorab-Kriterium
Das Kriterium MUST vor dem ersten Lauf auf den Seeds 4000 bis 4199 stehen und MUST danach unverändert bleiben. Gestützt gilt nur, wenn H in beiden Blöcken beide Gegner in mindestens drei der sechs Maße schlägt. Ein Schlag MUST ein gepaartes 95-%-Intervall auf der günstigen Seite sein, das 0 nicht enthält. Sonst MUST das Ergebnis nicht gestützt heißen.

#### Scenario: Urteil
- **WHEN** die Vergleichstabelle geschrieben wird
- **THEN** heißt das Urteil gestützt oder nicht gestützt
