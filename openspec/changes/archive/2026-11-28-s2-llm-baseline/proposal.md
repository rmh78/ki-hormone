# Proposal

## Why

Die Groq-Anmeldung hat nicht funktioniert. Harald hat einen kostenlosen Schlüssel aus Google AI Studio. Die Vergleichsbasis ohne Hormone soll die Gemini API im Free Tier sein. Das MacBook hat 8 GB RAM, deshalb bleibt ein kleines lokales Modell nur die Alternative.

## What Changes

- Standard-Erzeuger ist die Gemini API, Free Tier, Modell `gemini-3.6-flash`.
- RPM, RPD und Tokens pro Tag sind konfigurierbar. Die Defaults sind vorsichtige Platzhalter und nicht Googles Projektgrenzen.
- Der Schlüssel kommt nur aus `GEMINI_API_KEY` und steht nie im Repo, im Protokoll oder in Fehlermeldungen.
- Bei HTTP 429 wartet der Lauf mit Backoff. Die Tokenzahl kommt aus `usageMetadata` der Antwort, nicht aus einer Schätzung.
- Groq bleibt ein optionaler zweiter Anbieter. Ollama mit `llama3.2:3b` bleibt die lokale Alternative.
- Keine Hormone. Der Prüfer bleibt der einzige Fortschrittsrichter.
- Das konfigurierte Tageslimit kann Schritt 3 als reale Knappheit des Tokenbudgets nutzen.

## Capabilities

### New Capabilities

- `llm-generator`: Sprachmodell-Erzeuger. Gemini ist der Standard, Groq der optionale zweite Anbieter, Ollama die lokale Alternative.

### Modified Capabilities

- `search-loop`: Gemini, Groq und Ollama hängen an derselben `propose`-Schnittstelle wie Zufall und lokale Verbesserung.
- `event-stream`: `agent_action` trägt Anbieter, Modell, Ausgang, die Tokenzahl aus `usageMetadata` und die Kennzeichnung, ob die Grenzen Platzhalter sind. Nie den Schlüssel.
- `live-view`: Anbieter, Modell, Tokenverbrauch und verbleibendes Tageslimit.

## Impact

- Ein Gemini-Lauf braucht Netz und `GEMINI_API_KEY`. Ohne Schlüssel startet er nicht.
- Google veröffentlicht die Free-Tier-Grenzen dieses Modells nicht als feste Tabelle. Sie stehen pro Projekt in AI Studio und müssen dort abgelesen werden.
- Die Umsetzung spricht echte APIs nur im manuellen Smoke-Test an. Der normale Testlauf bleibt bei Fakes.

## Done When

Der Schritt ist fertig, wenn der Standardlauf Kandidaten über Gemini mit `gemini-3.6-flash` holt, der Schlüssel nur aus `GEMINI_API_KEY` kommt, RPM, RPD und Tokens pro Tag konfigurierbar sind und ungesetzt als Platzhalter 2, 10 und 20000 gelten, ein 429 mit Backoff gewartet wird, die Tokenzahl aus `usageMetadata.totalTokenCount` stammt, Groq optional und Ollama mit `llama3.2:3b` dieselbe Schnittstelle nutzen, keine Hormonfelder vorkommen und eine Verbesserung nur der Prüfer setzt.
