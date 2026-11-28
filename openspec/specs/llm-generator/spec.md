# llm-generator Specification

## Purpose

Holt Kandidaten von einem Sprachmodell, ohne Hormone und ohne eigenes Güteurteil. Standard ist die Gemini API im Free Tier. Groq ist optional, Ollama die lokale Alternative.

## Requirements

### Requirement: Gemini als Standard
Der Standard-Erzeuger MUST die Gemini API mit dem Modell `gemini-3.6-flash` nutzen. Basisadresse und Modellname MUST konfigurierbar sein. Die voreingestellte Basisadresse MUST `https://generativelanguage.googleapis.com/v1beta` sein.

#### Scenario: Ungesetzter Anbieter
- **WHEN** ein Modelllauf ohne gesetzten Anbieter startet
- **THEN** gehen die Anfragen an Gemini mit dem Modell `gemini-3.6-flash`

#### Scenario: Anderes Modell
- **WHEN** ein anderer Modellname gesetzt ist
- **THEN** verwendet der Lauf diesen Namen

### Requirement: Schlüssel nur aus der Umgebung
Der Gemini-Schlüssel MUST aus der Umgebungsvariable `GEMINI_API_KEY` kommen. Er MUST nicht im Repository, im Protokoll, in Ereignissen oder in Fehlermeldungen stehen. Fehlt er, MUST ein Gemini-Lauf nicht starten.

#### Scenario: Schlüssel fehlt
- **WHEN** der Anbieter Gemini ist und `GEMINI_API_KEY` leer ist
- **THEN** startet der Lauf nicht

#### Scenario: Protokoll
- **WHEN** ein Gemini-Lauf Ereignisse schreibt
- **THEN** enthält keine Zeile den Schlüsselwert

### Requirement: Platzhalter statt erfundener Grenzen
RPM, RPD und Tokens pro Tag MUST einzeln konfigurierbar sein. Ungesetzt MUST sie die Platzhalter 2, 10 und 20000 sein, und die Kennzeichnung `limits_are_placeholders` MUST wahr sein. Diese Zahlen MUST nicht als Google-Quota gelten.

#### Scenario: Nichts gesetzt
- **WHEN** keine Grenze gesetzt ist
- **THEN** gelten 2 Anfragen pro Minute, 10 pro Tag und 20000 Tokens pro Tag
- **AND** die Ereignisse kennzeichnen die Grenzen als Platzhalter

#### Scenario: Aus AI Studio übernommen
- **WHEN** die drei Grenzen gesetzt sind und `limits_are_placeholders` falsch ist
- **THEN** gelten die gesetzten Zahlen
- **AND** die Ereignisse kennzeichnen sie nicht als Platzhalter

### Requirement: Backoff und Tagesstopp
Bei HTTP 429 MUST der Lauf `Retry-After` in Sekunden abwarten, wenn der Header vorhanden ist. Sonst MUST er exponentiell und auf 60 Sekunden gedeckelt warten. Eine kurze Sperre MUST danach erneut versucht werden. Ein ausgeschöpftes Tageslimit MUST den Lauf mit dem Grund `provider_daily_limit` anhalten.

#### Scenario: Retry-After
- **WHEN** die API 429 mit `Retry-After` 2 antwortet
- **THEN** wartet der Lauf mindestens 2 Sekunden vor dem nächsten Versuch

#### Scenario: Tageslimit erreicht
- **WHEN** der lokale Zähler die gesetzte RPD oder die gesetzten Tokens pro Tag erreicht
- **THEN** endet der Lauf mit `provider_daily_limit`
- **AND** es geht keine weitere Modellanfrage hinaus

### Requirement: Tokenzahl aus usageMetadata
Die protokollierte Tokenzahl MUST `usageMetadata.totalTokenCount` sein. Fehlt `usageMetadata`, MUST keine Zahl geschätzt werden und der Schritt MUST ein Fehler sein.

#### Scenario: Metadaten vorhanden
- **WHEN** die Antwort `totalTokenCount` 120 meldet
- **THEN** ist die protokollierte Tokenzahl 120

#### Scenario: Metadaten fehlen
- **WHEN** die Antwort kein `usageMetadata` hat
- **THEN** schreibt der Lauf keine geschätzte Tokenzahl
- **AND** der Schritt endet als Fehler

### Requirement: Groq als optionaler Anbieter
Groq MUST nur laufen, wenn der Anbieter ausdrücklich `groq` ist. Schlüssel ist dann `GROQ_API_KEY`, das Modell voreingestellt `openai/gpt-oss-20b`. Die Schnittstelle MUST dieselbe `propose`-Funktion sein.

#### Scenario: Nicht gewählt
- **WHEN** der Anbieter Gemini ist
- **THEN** geht keine Anfrage an Groq

#### Scenario: Ausdrücklich gewählt
- **WHEN** der Anbieter `groq` ist und `GROQ_API_KEY` gesetzt ist
- **THEN** nutzt der Lauf Groq über dieselbe Schnittstelle

### Requirement: Ollama als lokale Alternative
Ollama MUST über dieselbe `propose`-Schnittstelle wählbar sein. Das Modell MUST `llama3.2:3b` sein. Ollama MUST kein Cloud-Modell ansprechen und MUST kein Modell herunterladen.

#### Scenario: Lokaler Anbieter
- **WHEN** der Anbieter Ollama ist
- **THEN** lautet das Modell `llama3.2:3b`

### Requirement: Kandidaten als JSON
Der Erzeuger MUST je Schritt genau n Mittelpunkte als JSON verlangen. Ein unlesbarer Antworttext MUST einmal wiederholt werden. Danach MUST der Schritt ohne Kandidat enden.

#### Scenario: Gültige Antwort
- **WHEN** das Modell n endliche Koordinatenpaare liefert
- **THEN** gibt der Erzeuger genau diese Mittelpunkte an die Schleife

#### Scenario: Zweimal unlesbar
- **WHEN** zwei Antworten hintereinander kein verwendbares JSON sind
- **THEN** übernimmt der Lauf aus diesem Schritt keine Lage

### Requirement: Ausfall ist sichtbar
Ist der gewählte Dienst beim Start nicht erreichbar, MUST der Lauf enden, ohne Kandidaten zu erfinden.

#### Scenario: Dienst antwortet nicht
- **WHEN** die Basisadresse die Verbindung ablehnt
- **THEN** entsteht ein beendeter Lauf ohne vorgeschlagene Mittelpunkte

### Requirement: Vergleichsbasis ohne Hormone
Prompt und Ereignisse dieser Bedingung MUST keine Hormonzustände D, N, S, A oder C enthalten. Die Sampling-Temperatur MUST konfigurierbar sein und MUST voreingestellt 0.7 betragen.

#### Scenario: Normaler Schritt
- **WHEN** der Erzeuger einen Kandidaten erfragt
- **THEN** enthält die Anfrage keinen Hormonwert
- **AND** die Sampling-Temperatur ist 0.7, sofern sie nicht gesetzt wurde

### Requirement: Kein eigenes Güteurteil
Der Erzeuger MUST eine Lage nicht als Verbesserung erklären. Fortschritt MUST allein vom Prüfer kommen.

#### Scenario: Modell lobt eine schlechte Lage
- **WHEN** die Antwort eine Lage enthält, deren Radius unter der Bestmarke liegt
- **THEN** bleibt die Bestmarke unverändert
