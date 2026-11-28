# Spec Delta

## ADDED Requirements

### Requirement: Replikation auf frischen Seeds
Die Replikation MUST H, P und K mit dem lokalen Erzeuger auf den Seeds 2000 bis 2199 ausführen. Startbudget MUST 5000, Schrittkosten 97, `tokens_per_unit` 70835, n=5 und die Obergrenze 150 sein. Der Kontrast H minus P MUST für die vier bisherigen Maße das bisherige Bootstrap nutzen.

#### Scenario: Frische Seeds
- **WHEN** die Replikation läuft
- **THEN** sind die Seeds 2000 bis 2199
- **AND** kein Seed aus 0 bis 99 oder aus 1000 bis 1099 kommt vor

#### Scenario: H gegen P
- **WHEN** der Kontrast H minus P berechnet wird
- **THEN** hat jedes der vier Maße eine mittlere gepaarte Differenz und ein 95-Prozent-Intervall

### Requirement: Ablation eines Politikwerts
H−N MUST wie H lesen und N in der Politik auf 0.5 festsetzen. H−A MUST A auf 0.5 festsetzen. H−S MUST S auf 0.5 festsetzen. Die geloggten Zustände MUST sich weiter bewegen. Die Energie-Regel MUST die von H bleiben. D und C MUST keinen neuen Hebel bekommen. Die Kontraste MUST H minus H−N, H minus H−A und H minus H−S sein, auf denselben Seeds und mit demselben Bootstrap.

#### Scenario: N bleibt im Log
- **WHEN** die Gruppe H−N ist und das geloggte N von 0.5 abweicht
- **THEN** liest die Politik N als 0.5

#### Scenario: A fest
- **WHEN** die Gruppe H−A ist
- **THEN** liest die Politik A als 0.5
- **AND** N und S aus dem Log

#### Scenario: S fest
- **WHEN** die Gruppe H−S ist
- **THEN** ist die Geduld der Politik 15

### Requirement: Neustarts und Streuung je Gruppe
Jede Gruppe dieser Replikation MUST die mittlere Anzahl der Geduld-Neustarts je Seed und die mittlere Streuung nennen, jeweils mit Stichprobenstreuung. Ein Neustart MUST ein Schritt mit `restart` wahr sein. Die Streuung eines Seeds MUST der Mittelwert seiner geloggten `sigma`-Werte sein. Diese beiden Angaben MUST keinen eigenen Kontrast bekommen.

#### Scenario: Zwei Neustarts
- **WHEN** ein Seed zwei Schritte mit `restart` wahr hat
- **THEN** zählt die Neustartzahl dieses Seeds 2

### Requirement: Replikationskurve
Die Kurve MUST H, P, K, H−N, H−A und H−S zeigen und MUST die Achsen beschriften und eine Legende tragen. `python -m ki_hormone.replicate` MUST die Tabelle nach `docs/results/replication.md` und die Kurve nach `docs/results/survival-replication.svg` schreiben. Der README MUST den Befehl nennen.

#### Scenario: Datei
- **WHEN** der Befehl im Repo-Wurzelverzeichnis läuft
- **THEN** enthält die Tabelle die sechs Gruppen, die zwei Mechanismusspalten und die vier Kontraste
- **AND** die Kurve nennt die sechs Gruppen
