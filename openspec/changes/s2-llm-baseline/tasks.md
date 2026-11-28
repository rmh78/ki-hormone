# Tasks

## 1. Gemini als Standard

- [ ] 1.1 Implementiere den Gemini-Erzeuger gegen eine austauschbare HTTP-Schnittstelle und prüfe mit einem lokalen Testserver, dass `usageMetadata.totalTokenCount` protokolliert wird und ein fehlendes `usageMetadata` keine geschätzte Tokenzahl erzeugt.
- [ ] 1.2 Prüfe, dass ohne `GEMINI_API_KEY` kein Gemini-Lauf startet und dass der Schlüssel weder in der Protokolldatei noch in einem Fehlertext steht.
- [ ] 1.3 Prüfe den Backoff: ein 429 mit `Retry-After` wartet diese Sekunden, eine kurze Sperre wird erneut versucht, und ein erreichtes Tageslimit beendet den Lauf mit `provider_daily_limit`.

## 2. Platzhalter, Groq und Ollama

- [ ] 2.1 Prüfe, dass ungesetzte Grenzen die Platzhalter 2 RPM, 10 RPD und 20000 Tokens pro Tag sind, dass `limits_are_placeholders` dabei wahr ist und dass jede Grenze einzeln überschreibbar ist.
- [ ] 2.2 Hänge Gemini, Groq und Ollama an dieselbe `propose`-Schnittstelle. Prüfe, dass Gemini der Default ist, Groq nur auf Wunsch läuft und Ollama `llama3.2:3b` nutzt. Die Bestmarke setzt nur der Prüfer.
- [ ] 2.3 Prüfe an `agent_action`, dass Anbieter, Modell, Ausgang, Tokenzahl und die Platzhalter-Kennzeichnung sichtbar sind und keine Hormonfelder vorkommen.

## Workflow follow-up

- Nicht implementieren, bis Schritt 2 ausdrücklich geöffnet ist. Das Tageslimit bleibt für Schritt 3 als Knappheit notiert.
