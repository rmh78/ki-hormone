# Spec Delta

## MODIFIED Requirements

### Requirement: Gemini als Standard
Der Standard-Erzeuger MUST die Gemini API nutzen. Das Modell MUST aus `GEMINI_MODEL` kommen, ungesetzt `gemini-3.1-flash-lite`. Bei Groq MUST das Modell aus `GROQ_MODEL` kommen, ungesetzt `openai/gpt-oss-20b`. Die Basisadresse MUST konfigurierbar sein und ungesetzt `https://generativelanguage.googleapis.com/v1beta` sein. Ereignisse MUST das verwendete Modell nennen.

#### Scenario: Ungesetzter Anbieter
- **WHEN** ein Modelllauf ohne gesetztes Modell startet
- **THEN** gehen die Anfragen an Gemini mit `gemini-3.1-flash-lite`
- **AND** das Ereignis nennt dieses Modell

#### Scenario: Anderes Modell
- **WHEN** ein anderer Modellname gesetzt ist
- **THEN** verwendet der Lauf diesen Namen

#### Scenario: Umgebungsvariable
- **WHEN** `GEMINI_MODEL` gesetzt ist
- **THEN** verwendet der Lauf diesen Namen in Anfrage und Ereignis

#### Scenario: Groq-Modell
- **WHEN** der Anbieter Groq ist und `GROQ_MODEL` gesetzt ist
- **THEN** verwendet der Lauf diesen Namen

## ADDED Requirements

### Requirement: Vorübergehende HTTP-Fehler
HTTP 500, 502, 503 und 504 MUST mit begrenztem exponentiellem Backoff wiederholt werden, höchstens dreimal und höchstens 60 Sekunden. Die Wartezeit MUST über die injizierbare Uhr laufen. Danach MUST der Schritt mit dem API-Fehlerdetail fehlschlagen.

#### Scenario: 503 dann Erfolg
- **WHEN** die erste Antwort 503 ist und die nächste einen Kandidaten liefert
- **THEN** liefert der Schritt den Kandidaten
- **AND** die Uhr hat die Wartezeit aufgenommen

#### Scenario: 503 bleibt
- **WHEN** jede Wiederholung 503 liefert
- **THEN** endet der Schritt mit einem Detail, das `503` und `UNAVAILABLE` enthält

### Requirement: API-Fehlerdetail
Jedes Nicht-2xx, das im Fehlschlag endet, MUST im `agent_action` ein `detail` tragen. Es MUST den HTTP-Status und, falls vorhanden, `error.status` und `error.message` enthalten. Es MUST den API-Schlüssel und Antwort-Header auslassen. Unlesbarer Modelltext MUST das eigene Detail `unreadable` behalten.

#### Scenario: 400
- **WHEN** die API mit 400 und einer Fehlermeldung antwortet
- **THEN** enthält `detail` den Status und die Meldung
- **AND** der Schlüssel steht nicht darin

#### Scenario: Unlesbar
- **WHEN** die Antwort kein Kandidaten-JSON ist
- **THEN** ist `detail` `unreadable`
