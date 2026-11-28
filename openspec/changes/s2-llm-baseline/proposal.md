# Proposal

## Why

Haralds MacBook hat 8 GB RAM. Ein 20B-Modell lokal zu laden passt dort nicht. Die Vergleichsbasis ohne Hormone soll trotzdem ein Sprachmodell sein: die kostenlose Groq-API, ohne Karte. Ollama bleibt für ein kleines Modell dieselbe Schnittstelle, nicht der Standard.

## What Changes

- Standard-Erzeuger ist Groq, Free Plan, Modell `openai/gpt-oss-20b`.
- RPM, RPD, TPM und TPD sind konfigurierbar. Die Defaults sind die am 28. November 2026 geprüften Tabellenwerte.
- Der API-Schlüssel kommt nur aus `GROQ_API_KEY` und steht nie im Repo, im Protokoll oder in Fehlermeldungen.
- Bei HTTP 429 wartet der Lauf mit Backoff. Die Tokenzahl kommt aus `usage` der Antwort, nicht aus einer Schätzung.
- Ollama bleibt eine lokale Alternative mit `llama3.2:3b` oder `gemma4:e4b`.
- Keine Hormone. Der Prüfer bleibt der einzige Fortschrittsrichter.
- Das harte Tageslimit wird hier nur festgehalten. Schritt 3 kann es als reale Knappheit des Tokenbudgets nutzen.

## Capabilities

### New Capabilities

- `llm-generator`: Sprachmodell-Erzeuger. Groq ist der Standard, Ollama die lokale Alternative, beide ohne Hormone.

### Modified Capabilities

- `search-loop`: Groq und Ollama hängen an derselben `propose`-Schnittstelle wie Zufall und lokale Verbesserung.
- `event-stream`: `agent_action` trägt Anbieter, Modell, Ausgang und die Tokenzahl aus der Antwort, nie den Schlüssel.

## Impact

- Ein Lauf mit Groq braucht Netz und `GROQ_API_KEY`. Ohne Schlüssel startet er nicht.
- Die vier Grenzen sind Defaults und dürfen überschrieben werden, weil Groq die Konsole als maßgeblich bezeichnet.
- Gemini Free Tier ist hier kein Anbieter. Schritt 5 merkt ihn als möglichen zweiten Stamm vor.
- Noch kein Tokenbudget und keine Hormone. Dieser Vorschlag wird nicht implementiert.

## Done When

Der Schritt ist fertig, wenn der Standardlauf Kandidaten über Groq mit `openai/gpt-oss-20b` holt, der Schlüssel nur aus der Umgebung kommt, die vier Grenzen konfigurierbar auf 30, 1000, 8000 und 200000 stehen, ein 429 mit Backoff gewartet wird, die Tokenzahl aus `usage` stammt, Ollama mit `llama3.2:3b` oder `gemma4:e4b` dieselbe Schnittstelle nutzt, keine Hormonfelder vorkommen und eine Verbesserung nur der Prüfer setzt.
