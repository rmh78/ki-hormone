# Spec Delta

## ADDED Requirements

### Requirement: Verbindung bleibt
Die Ansicht MUST eine abgebrochene WebSocket-Verbindung erneut aufbauen. Die Wartezeit MUST bei 0.5 Sekunden beginnen, sich je Versuch verdoppeln und MUST 5 Sekunden nicht überschreiten.

#### Scenario: Abbruch
- **WHEN** die Verbindung abbricht
- **THEN** verbindet die Ansicht erneut
- **AND** die Wartezeit beginnt bei 0.5 Sekunden und bleibt bei höchstens 5 Sekunden

### Requirement: Aktuellen Lauf nachziehen
Nach dem Wiederverbinden MUST die Ansicht den aktuellen Lauf von seinem Beginn an zeigen.

#### Scenario: Lauf läuft schon
- **WHEN** die Ansicht nach einem Abbruch wieder verbindet und ein Lauf vorliegt
- **THEN** beginnt die übernommene Folge mit `run_started`

### Requirement: Neuer Lauf übernimmt
Ein `run_started` MUST die Ansicht auf diesen Lauf umschalten, auch wenn sie gerade einen älteren Stand zeigt.

#### Scenario: Neuer Lauf
- **WHEN** ein neuer Lauf startet, während die Ansicht einen älteren Stand zeigt
- **THEN** zeigt sie den neuen Lauf

### Requirement: Verbindung sichtbar
Die Ansicht MUST sichtbar machen, ob sie verbunden ist oder neu verbindet.

#### Scenario: Indikator
- **WHEN** die Verbindung steht
- **THEN** zeigt die Ansicht, dass sie verbunden ist
- **AND** nach einem Abbruch zeigt sie, dass sie neu verbindet

### Requirement: Seite nicht cachen
Die Antworten für `/`, `/static/`-Skripte und `/static/`-Styles MUST `Cache-Control: no-store` tragen.

#### Scenario: Frische Seite
- **WHEN** der Browser die Seite, ein Skript oder ein Style lädt
- **THEN** trägt die Antwort `Cache-Control: no-store`
