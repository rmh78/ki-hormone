# Spec Delta

## Purpose

Holt Kandidaten für die Kreispackung von einem lokalen Ollama-Modell. Der Agent ist die Vergleichsbasis ohne Hormone und ohne eigenes Güteurteil.

## ADDED Requirements

### Requirement: Nur lokales Ollama
Der Agent MUST ein konfigurierbares lokales Ollama unter der Voreinstellung `http://127.0.0.1:11434` verwenden. Er MUST kein Cloud-Modell ansprechen und MUST kein Modell herunterladen.

#### Scenario: Erreichbares lokales Modell
- **WHEN** ein Lauf mit gesetztem Modellnamen startet und Ollama antwortet
- **THEN** gehen die Anfragen nur an diese lokale Basisadresse

#### Scenario: Modellname fehlt
- **WHEN** kein Modellname gesetzt ist
- **THEN** startet der Lauf nicht

### Requirement: Kandidaten als JSON
Der Agent MUST je Schritt eine Antwort mit genau n Mittelpunkten als JSON verlangen. Ein unlesbarer Antworttext MUST einmal wiederholt werden. Danach MUST der Schritt ohne Kandidat enden und ein Ereignis `agent_action` den Fehler tragen.

#### Scenario: Gültige Antwort
- **WHEN** das Modell n endliche Koordinatenpaare liefert
- **THEN** gibt der Erzeuger genau diese Mittelpunkte an die Schleife

#### Scenario: Zweimal unlesbar
- **WHEN** zwei Antworten hintereinander kein verwendbares JSON sind
- **THEN** übernimmt der Lauf aus diesem Schritt keine Lage

### Requirement: Ausfall ist sichtbar
Ist Ollama beim Start nicht erreichbar, MUST der Lauf enden, ohne Kandidaten zu erfinden. Der Grund MUST `ollama_unreachable` sein.

#### Scenario: Dienst antwortet nicht
- **WHEN** die Basisadresse die Verbindung ablehnt
- **THEN** entsteht ein beendeter Lauf ohne vorgeschlagene Mittelpunkte

### Requirement: Vergleichsbasis ohne Hormone
Prompt und Ereignisse dieser Bedingung MUST keine Hormonzustände D, N, S, A oder C enthalten. Die Sampling-Temperatur MUST konfigurierbar sein und MUST voreingestellt 0.7 betragen.

#### Scenario: Normaler Schritt
- **WHEN** der Agent einen Kandidaten erfragt
- **THEN** enthält die Anfrage keinen Hormonwert
- **AND** die Sampling-Temperatur ist 0.7, sofern sie nicht gesetzt wurde

### Requirement: Kein eigenes Güteurteil
Der Agent MUST eine Lage nicht als Verbesserung erklären. Fortschritt MUST allein vom Prüfer kommen.

#### Scenario: Modell lobt eine schlechte Lage
- **WHEN** die Antwort eine Lage enthält, deren Radius unter der Bestmarke liegt
- **THEN** bleibt die Bestmarke unverändert
