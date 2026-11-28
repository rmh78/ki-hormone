# token-budget Specification

## Purpose

Führt das Tokenbudget als Körper. Nur ein vom Prüfer bestätigter Fortschritt bringt Einnahmen, und bei null stirbt der Agent.

## Requirements

### Requirement: Begrenztes Startbudget
Ein Agent MUST mit einem positiven ganzzahligen Startbudget beginnen. Die Voreinstellung MUST 100000 Tokens sein. Das Konto MUST nie negativ werden.

#### Scenario: Start
- **WHEN** ein Budget-Lauf ohne gesetztes Startbudget beginnt
- **THEN** steht das Konto auf 100000

### Requirement: Abbuchung echter Tokens
Jeder ausgeführte Modellaufruf MUST die von der API gemeldete Tokenzahl abbuchen. Bei Gemini ist das `totalTokenCount`. Ein Aufruf, dessen Kosten das Restbudget übersteigen, MUST nicht ausgeführt werden.

#### Scenario: Bezahlbarer Aufruf
- **WHEN** die Gemini-Antwort `totalTokenCount` 120 meldet und das Konto höher steht
- **THEN** sinkt das Konto um 120

#### Scenario: Zu teurer Aufruf
- **WHEN** die voraussichtlichen Kosten das Restbudget übersteigen
- **THEN** findet kein Modellaufruf statt

### Requirement: Einnahme nur für bestätigten Fortschritt
Eine Einnahme MUST nur entstehen, wenn der Prüfer einen gültigen Radius meldet, der die letzte bestätigte Bestmarke um mehr als die Toleranz übersteigt. Die Belohnung MUST `floor(delta_r * tokens_per_unit)` Tokens sein. `tokens_per_unit` MUST voreingestellt 10000 sein. Ein Mensch oder das Sprachmodell MUST den Betrag nicht festlegen.

#### Scenario: Radiuszuwachs
- **WHEN** der bestätigte Radius um 0.01 steigt und `tokens_per_unit` 10000 ist
- **THEN** beträgt die Belohnung 100 Tokens

#### Scenario: Kein Zuwachs
- **WHEN** der Prüfer keine Verbesserung meldet
- **THEN** bleibt die Einnahme 0

### Requirement: Kredit von 25 Prozent
Vom Belohnungsbetrag MUST sofort `reward * 25 // 100` gutgeschrieben werden. Der Rest MUST ausstehen, bis die versteckte Nachprüfung ihn freigibt oder verwirft.

#### Scenario: Teilbar durch vier
- **WHEN** die Belohnung 100 Tokens beträgt
- **THEN** werden 25 sofort gutgeschrieben
- **AND** 75 bleiben ausstehend

#### Scenario: Kleine Belohnung
- **WHEN** die Belohnung 3 Tokens beträgt
- **THEN** ist der Sofortkredit 0
- **AND** 3 Tokens bleiben ausstehend

### Requirement: Versteckte Nachprüfung
Die Nachprüfung MUST jede Koordinate auf das nächste Vielfache von `1e-6` runden, bei gleichem Abstand zur geraden Seite, und MUST mit Toleranz `1e-12` gegen die letzte bestätigte Bestmarke prüfen. Der Agent MUST die gerundeten Koordinaten und diese Toleranz nicht sehen. Besteht die Lage, MUST der ausstehende Rest ausgezahlt werden. Scheitert sie, MUST der Sofortkredit zurückgebucht werden, mindestens bis 0, und die sichtbare Bestmarke MUST auf die letzte bestätigte Lage zurückkehren.

#### Scenario: Bestandene Nachprüfung
- **WHEN** die gerundete Lage den letzten bestätigten Radius übertrifft
- **THEN** wird der ausstehende Rest gutgeschrieben

#### Scenario: Gescheiterte Nachprüfung
- **WHEN** die gerundete Lage den letzten bestätigten Radius nicht übertrifft
- **THEN** wird der Sofortkredit abgezogen
- **AND** die Bestmarke ist wieder die letzte bestätigte Lage

### Requirement: Tagesgrenze als Knappheit
Die konfigurierbare Tagesgrenze des aktiven Anbieters MUST weitere Modellaufrufe sperren, solange sie ausgeschöpft ist, auch wenn das interne Budget noch positiv ist. Diese Sperre MUST das interne Budget nicht auf null setzen und MUST nicht für sich den Tod auslösen. Ein Minutenlimit MUST mit Backoff überbrückt werden. Für Gemini MUST die ungesetzte Grenze der Platzhalter aus Schritt 2 sein.

#### Scenario: Tageslimit bei positivem Konto
- **WHEN** die Tagesgrenze erreicht ist und das interne Budget positiv bleibt
- **THEN** geht kein weiterer Modellaufruf hinaus
- **AND** das Konto bleibt positiv
- **AND** es gibt kein `agent_died` allein deshalb

#### Scenario: Minutenlimit
- **WHEN** nur das Minutenlimit erreicht ist
- **THEN** wartet der Lauf mit Backoff und darf danach erneut anfragen

### Requirement: Tod bei null
Erreicht das Konto 0, MUST der Agent sterben und MUST keine weiteren Tokens ausgeben. Ein Ereignis `agent_died` MUST den Tod tragen.

#### Scenario: Konto aufgebraucht
- **WHEN** eine Abbuchung das Konto auf 0 setzt
- **THEN** endet der Agent
- **AND** es folgt kein weiterer Modellaufruf
