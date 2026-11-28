# Spec Delta

## REMOVED Requirements

### Requirement: Abbuchung echter Tokens

### Requirement: Kredit von 25 Prozent

### Requirement: Versteckte Nachprüfung

## ADDED Requirements

### Requirement: Reservierung vor dem Aufruf
Vor jedem Modellaufruf MUST das Konto um die Prompt-Tokens plus `maxOutputTokens` sinken. Prompt-Tokens MUST die Zahl der durch Leerzeichen getrennten Wörter des Prompts sein. `maxOutputTokens` MUST 256 sein und im Aufruf stehen. Reicht das Konto nicht, MUST kein Aufruf starten und der Agent sterben.

#### Scenario: Preis vor der Antwort
- **WHEN** ein Aufruf startet und das Konto die Reservierung deckt
- **THEN** sinkt das Konto vor der Antwort um diese Reservierung

#### Scenario: Reservierung passt nicht
- **WHEN** die Reservierung größer ist als das Restkonto
- **THEN** findet kein Modellaufruf statt
- **AND** der Agent stirbt mit dem Restkonto

### Requirement: Abrechnung nach der Antwort
Nach der Antwort MUST die gemeldete Tokenzahl gelten und der nicht verbrauchte Teil der Reservierung zurückgebucht werden. Bei Gemini ist die Meldung `totalTokenCount`. Fehlt sie, MUST die Reservierung bleiben. Beide Versuche eines unlesbaren Schritts MUST abgerechnet werden.

#### Scenario: Rückbuchung
- **WHEN** die Antwort 120 Tokens meldet und die Reservierung höher war
- **THEN** entspricht der Kontostand dem Stand vor der Reservierung minus 120

#### Scenario: Zwei unlesbare Versuche
- **WHEN** beide Versuche unlesbar sind und Tokenzahlen melden
- **THEN** werden beide Zahlen abgebucht

### Requirement: Sofortanteil 75 Prozent
Vom Belohnungsbetrag MUST sofort `reward * 75 // 100` gutgeschrieben werden. Der Rest MUST ausstehen, bis der Held-out-Satz ihn freigibt oder er verfällt. Der Sofortanteil MUST bei einem Fehlschlag nicht zurückgebucht werden.

#### Scenario: Teilung
- **WHEN** die Belohnung 100 Tokens beträgt
- **THEN** werden 75 sofort gutgeschrieben
- **AND** 25 bleiben ausstehend

#### Scenario: Kleine Belohnung
- **WHEN** die Belohnung 3 Tokens beträgt
- **THEN** ist der Sofortanteil 2
- **AND** 1 Token bleibt ausstehend

### Requirement: Held-out-Satz
Der Held-out-Satz MUST aus drei Aufgaben mit den Seeds 1000003, 1000004 und 1000005 bestehen. Jede MUST `n` Punkte wie der Zufallserzeuger ziehen. Diese Punkte MUST im Prompt fehlen. Der ausstehende Anteil MUST nur ausgezahlt werden, wenn der Kandidatenradius größer ist als der größte Held-out-Radius. Sonst MUST er verfallen. `holdout_checked` MUST die drei Radien, den Kandidatenradius und die Entscheidung tragen.

#### Scenario: Bestätigt
- **WHEN** der Kandidatenradius den größten Held-out-Radius übertrifft
- **THEN** wird der ausstehende Anteil gutgeschrieben

#### Scenario: Verfallen
- **WHEN** der Kandidatenradius den größten Held-out-Radius nicht übertrifft
- **THEN** verfällt der ausstehende Anteil
- **AND** der Sofortanteil bleibt

## MODIFIED Requirements

### Requirement: Tod bei null
Nach den Kosten eines Schritts MUST zuerst der Sofortanteil gutgeschrieben werden. Danach MUST der Agent sterben, wenn das Konto 0 ist. Der ausstehende Anteil MUST vor dieser Prüfung nicht zählen. `agent_died` MUST den Kontostand in diesem Moment tragen. Danach MUST kein weiterer Aufruf starten.

#### Scenario: Konto aufgebraucht
- **WHEN** eine Abbuchung das Konto auf 0 setzt und der Sofortanteil 0 ist
- **THEN** endet der Agent
- **AND** es folgt kein weiterer Modellaufruf

#### Scenario: Sofortanteil rettet
- **WHEN** die Kosten das Konto auf 0 setzen und der Sofortanteil positiv ist
- **THEN** lebt der Agent nach diesem Schritt

#### Scenario: Ausstehender Anteil rettet nicht
- **WHEN** die Kosten das Konto auf 0 setzen und der Sofortanteil 0 ist
- **THEN** stirbt der Agent
- **AND** der ausstehende Anteil wird nicht gutgeschrieben
