# Spec Delta

## MODIFIED Requirements

### Requirement: Fünf langsame Zustände
Der Agent MUST die Zustände D, N, S, A und C führen. Jeder MUST im Intervall von 0 bis 1 liegen und bei 0.5 starten, sofern kein geerbter Sollwert etwas anderes sagt. Der ereignisgetriebene Anteil eines Schritts MUST höchstens 0.05 betragen. Der Abbau zum Grundwert kommt davor und zählt nicht zu diesem Deckel. Dieselbe Historie MUST dieselben Verläufe ergeben.

#### Scenario: Startwerte
- **WHEN** ein Hormon-Lauf ohne geerbte Sollwerte beginnt
- **THEN** stehen D, N, S, A und C auf 0.5

#### Scenario: Ein Schritt
- **WHEN** ein Zustand sich vom Startwert 0.5 aus aktualisiert
- **THEN** liegt er weiter zwischen 0 und 1
- **AND** der Abstand zum vorigen Wert ist höchstens 0.05

## REMOVED Requirements

### Requirement: Noradrenalin folgt der Unsicherheit
**Reason:** Die Regel hat N bei fehlendem Fortschritt ständig angehoben, bis es am Wert 1 klebte.
**Migration:** N folgt der Überraschung gegenüber dem Fehler-EMA. Der Abbau zieht alle fünf Zustände zum Grundwert 0.5.

## ADDED Requirements

### Requirement: Abbau zum Grundwert
D, N, S, A und C MUST sich in jedem Schritt vor den Ereignissen zum Grundwert 0.5 abbauen. Die Verschiebung MUST `(0.5 - x) * (1 - 2^(-1/h))` sein. Die Halbwertszeit h MUST Konfiguration sein, mit den Werten N 8, A 8, D 10, C 20 und S 30. Ohne Ereignisse MUST jeder Zustand von 0 und von 1 aus wieder bei 0.5 ankommen.

#### Scenario: Ohne Ereignisse
- **WHEN** ein Zustand bei 0 oder bei 1 startet und nur der Abbau läuft
- **THEN** liegt er nach vielen Schritten wieder bei 0.5

#### Scenario: Halbwertszeit
- **WHEN** N bei 1 startet und acht Schritte nur der Abbau läuft
- **THEN** liegt N bei 0.75

### Requirement: Noradrenalin folgt der Überraschung
N MUST sich um `0.03 * clip(z - 1, -1, 1)` verschieben. z MUST `|delta| / EMA` sein. Das EMA MUST das Fehler-EMA mit Gewicht 0.1 sein und MUST vor dem Nachziehen gelesen werden. Ist das EMA 0 und der Fehler 0, MUST die Verschiebung 0 sein. Ist das EMA 0 und der Fehler positiv, MUST die Verschiebung +0.03 sein. Ein Schritt ohne Fortschritt MUST N nicht mehr allein deshalb heben.

#### Scenario: Lange Durststrecke
- **WHEN** zwanzig Schritte den Fehler 0 haben und das EMA bei 0 startet
- **THEN** bleibt N auf 0.5

#### Scenario: Erster großer Fehler
- **WHEN** der Betrag des Fehlers positiv ist und das EMA noch 0 ist
- **THEN** steigt N um 0.03

### Requirement: Verlauf ohne Kleben
Ein lokaler Lauf der Gruppe H MUST die Verläufe von D, N, S, A und C zeichnen, mit Legende und beschrifteten Achsen. D, N, S und A MUST in diesem Lauf nicht über viele Schritte innerhalb von 0.02 an 0 oder an 1 liegen. C MAY am Wert 1 liegen, solange das Budget in fast jedem Schritt fällt.

#### Scenario: Gezeichneter Lauf
- **WHEN** der festgelegte lokale Lauf ausgewertet wird
- **THEN** liegen D, N, S und A nie 24 Schritte lang am Rand
- **AND** die Grafik nennt D, N, S, A, C, den Schritt und den Zustand
