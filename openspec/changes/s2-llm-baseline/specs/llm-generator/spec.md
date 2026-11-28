# Spec Delta

## Purpose

Holt Kandidaten von einem Sprachmodell, ohne Hormone und ohne eigenes Güteurteil. Standard ist die kostenlose Groq-API. Ollama ist die lokale Alternative auf einem Rechner mit wenig RAM.

## ADDED Requirements

### Requirement: Groq als Standard
Der Standard-Erzeuger MUST die Groq-API mit dem Modell `openai/gpt-oss-20b` nutzen. Basisadresse und Modellname MUST konfigurierbar sein. Die voreingestellte Basisadresse MUST `https://api.groq.com/openai/v1` sein.

#### Scenario: Ungesetzter Anbieter
- **WHEN** ein Modelllauf ohne gesetzten Anbieter startet
- **THEN** gehen die Anfragen an Groq mit dem Modell `openai/gpt-oss-20b`

#### Scenario: Andere Basisadresse
- **WHEN** eine andere Basisadresse gesetzt ist
- **THEN** gehen die Anfragen an diese Adresse

### Requirement: Schlüssel nur aus der Umgebung
Der Groq-Schlüssel MUST aus der Umgebungsvariable `GROQ_API_KEY` kommen. Er MUST nicht im Repository, im Protokoll, in Ereignissen oder in Fehlermeldungen stehen. Fehlt er, MUST ein Groq-Lauf nicht starten.

#### Scenario: Schlüssel fehlt
- **WHEN** der Anbieter Groq ist und `GROQ_API_KEY` leer ist
- **THEN** startet der Lauf nicht

#### Scenario: Protokoll
- **WHEN** ein Groq-Lauf Ereignisse schreibt
- **THEN** enthält keine Zeile den Schlüsselwert

### Requirement: Konfigurierbare Grenzen
RPM, RPD, TPM und TPD MUST einzeln konfigurierbar sein. Ungesetzt MUST sie 30, 1000, 8000 und 200000 sein.

#### Scenario: Defaults
- **WHEN** keine Grenze gesetzt ist
- **THEN** gelten 30 Anfragen pro Minute, 1000 pro Tag, 8000 Tokens pro Minute und 200000 Tokens pro Tag

#### Scenario: Überschriebenes Tageslimit
- **WHEN** TPD auf einen anderen positiven Wert gesetzt ist
- **THEN** gilt dieser Wert statt 200000

### Requirement: Backoff und Tagesstopp
Bei HTTP 429 MUST der Lauf `retry-after` in Sekunden abwarten, wenn der Header vorhanden ist. Sonst MUST er exponentiell und gedeckelt warten. Ein Minutenlimit MUST danach erneut versuchen. Ein ausgeschöpftes Tageslimit MUST den Lauf mit dem Grund `provider_daily_limit` anhalten und MUST nicht weiter anfragen.

#### Scenario: retry-after
- **WHEN** Groq 429 mit `retry-after` 2 antwortet
- **THEN** wartet der Lauf mindestens 2 Sekunden vor dem nächsten Versuch

#### Scenario: Tagesanfragen aufgebraucht
- **WHEN** die verbleibenden Tagesanfragen 0 sind
- **THEN** endet der Lauf mit `provider_daily_limit`
- **AND** es geht keine weitere Modellanfrage hinaus

### Requirement: Tokenzahl aus der Antwort
Die protokollierte Tokenzahl MUST `prompt_tokens` plus `completion_tokens` aus `usage` sein. Gegen die lokalen Grenzen MUST der Lauf gemeldete Cached-Tokens davon abziehen. Fehlt `usage`, MUST keine Zahl geschätzt werden und der Schritt MUST ein Fehler sein.

#### Scenario: usage vorhanden
- **WHEN** die Antwort 80 Prompt-Tokens und 40 Completion-Tokens meldet
- **THEN** ist die protokollierte Tokenzahl 120

#### Scenario: usage fehlt
- **WHEN** die Antwort kein `usage`-Objekt hat
- **THEN** schreibt der Lauf keine geschätzte Tokenzahl
- **AND** der Schritt endet als Fehler

### Requirement: Ollama als lokale Alternative
Ollama MUST über dieselbe `propose`-Schnittstelle wählbar sein. Die erlaubten Modelle MUST `llama3.2:3b` und `gemma4:e4b` sein. Die Voreinstellung MUST `llama3.2:3b` sein. Ollama MUST kein Cloud-Modell ansprechen und MUST kein Modell herunterladen.

#### Scenario: Lokale Voreinstellung
- **WHEN** der Anbieter Ollama ist und kein Modell gesetzt ist
- **THEN** lautet das Modell `llama3.2:3b`

#### Scenario: Unbekanntes lokales Modell
- **WHEN** ein anderes Modell als `llama3.2:3b` oder `gemma4:e4b` verlangt wird
- **THEN** startet der Lauf nicht

### Requirement: Kandidaten als JSON
Der Erzeuger MUST je Schritt genau n Mittelpunkte als JSON verlangen. Ein unlesbarer Antworttext MUST einmal wiederholt werden. Danach MUST der Schritt ohne Kandidat enden.

#### Scenario: Gültige Antwort
- **WHEN** das Modell n endliche Koordinatenpaare liefert
- **THEN** gibt der Erzeuger genau diese Mittelpunkte an die Schleife

#### Scenario: Zweimal unlesbar
- **WHEN** zwei Antworten hintereinander kein verwendbares JSON sind
- **THEN** übernimmt der Lauf aus diesem Schritt keine Lage

### Requirement: Ausfall ist sichtbar
Ist Groq oder Ollama beim Start nicht erreichbar, MUST der Lauf enden, ohne Kandidaten zu erfinden.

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
