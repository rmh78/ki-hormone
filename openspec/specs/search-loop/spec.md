# search-loop Specification

## Purpose

Erzeugt Kandidaten über eine austauschbare Schnittstelle und übernimmt eine neue Bestmarke nur nach dem Urteil des Prüfers. Zufall und lokale Verbesserung sind die beiden Erzeuger von Schritt 1.

## Requirements

### Requirement: Austauschbarer Kandidatenerzeuger
Die Schleife MUST Kandidaten nur über eine Erzeugerschnittstelle beziehen. Ein anderer Erzeuger MUST eingesetzt werden können, ohne die Übernahme der Bestmarke zu ändern.

#### Scenario: Test-Erzeuger
- **WHEN** ein Erzeuger feste Mittelpunkte liefert
- **THEN** prüft die Schleife genau diese Mittelpunkte
- **AND** die Übernahmeregel bleibt dieselbe

### Requirement: Zufallskandidaten
Der Zufallserzeuger MUST bei jedem Schritt n Mittelpunkte unabhängig und gleichverteilt im Einheitsquadrat vorschlagen und MUST dafür nur den Zufallsstrom des Laufs nutzen.

#### Scenario: Im Quadrat
- **WHEN** der Zufallserzeuger einen Kandidaten vorschlägt
- **THEN** liegt jede Koordinate im Intervall von 0 bis 1

### Requirement: Lokale Verbesserung
Der lokale Erzeuger MUST die aktuelle Bestpackung mit normalverteilter Streuung verschieben und gelegentlich eine neue Zufallslage vorschlagen. Er MUST dafür nur den Zufallsstrom des Laufs nutzen. Die Verschiebung MUST das Quadrat verlassen dürfen.

#### Scenario: Streuung verlässt das Quadrat
- **WHEN** die Bestpackung am Rand liegt und die Streuung groß genug ist
- **THEN** kann ein Vorschlag eine Koordinate außerhalb von 0 bis 1 haben
- **AND** die Schleife prüft diesen Vorschlag trotzdem

### Requirement: Nur der Prüfer übernimmt
Die Schleife MUST eine neue Bestpackung nur übernehmen, wenn der Prüfer sie für gültig hält und ihr Radius die bisherige Bestmarke um mehr als die Toleranz übersteigt. Sie MUST Verstöße gegen den Radius der aktuellen Bestpackung melden, sobald eine Bestpackung existiert.

#### Scenario: Schlechtere Lage
- **WHEN** ein Kandidat einen kleineren Radius hat als die Bestmarke
- **THEN** bleibt die Bestmarke unverändert
- **AND** das Urteil nennt die Verstöße gegen den besten Radius

#### Scenario: Erste gültige Lage
- **WHEN** noch keine Bestpackung existiert und der Kandidat gültig ist
- **THEN** wird er zur Bestpackung

### Requirement: Reproduzierbarer Seed
Bei gleichem n, gleichem Seed, gleichem Erzeuger und gleicher Schrittzahl MUST die Folge der Mittelpunkte und der Prüferurteile übereinstimmen. Ein Versuchslauf MUST n aus dem Bereich 5 bis 30 verwenden.

#### Scenario: Zwei Läufe
- **WHEN** zwei Läufe mit denselben Parametern starten
- **THEN** stimmen Mittelpunkte, Gültigkeit und Radien schrittweise überein

#### Scenario: n außerhalb des Versuchsbereichs
- **WHEN** ein Versuch mit n kleiner als 5 oder größer als 30 gestartet wird
- **THEN** startet der Lauf nicht

### Requirement: Sprachmodell an derselben Schnittstelle
Die Schleife MUST Gemini, Groq und Ollama über dieselbe `propose`-Schnittstelle rufen wie Zufall und lokale Verbesserung. Der Austausch des Erzeugers MUST die Regel nicht ändern, nach der nur der Prüfer eine Bestmarke übernimmt. Der voreingestellte Modellerzeuger MUST Gemini sein.

#### Scenario: Austausch ohne neue Schleife
- **WHEN** ein Lauf den Erzeuger `ollama` statt `gemini` verwendet
- **THEN** prüft dieselbe Schleife die gelieferten Mittelpunkte
- **AND** eine schlechtere Lage wird nicht zur Bestmarke
