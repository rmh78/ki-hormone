# Tasks

## 1. Groq als Standard

- [ ] 1.1 Implementiere den Groq-Erzeuger gegen eine austauschbare HTTP-Schnittstelle und prüfe mit einem lokalen Testserver, dass `usage.prompt_tokens` und `usage.completion_tokens` protokolliert werden und eine fehlende `usage` keine geschätzte Tokenzahl erzeugt.
- [ ] 1.2 Prüfe, dass ohne `GROQ_API_KEY` kein Lauf startet und dass der Schlüssel weder in der Protokolldatei noch in einem Fehlertext steht.
- [ ] 1.3 Prüfe den Backoff: ein 429 mit `retry-after` wartet diese Sekunden, ein Minutenlimit wird erneut versucht, und `remaining-requests` 0 beendet den Lauf mit `provider_daily_limit`.

## 2. Grenzen und Ollama

- [ ] 2.1 Prüfe, dass die ungesetzten Grenzen 30, 1000, 8000 und 200000 sind und dass jede einzeln überschreibbar ist. Cached Tokens zählen nicht gegen die lokale Grenze.
- [ ] 2.2 Hänge Groq und Ollama an dieselbe `propose`-Schnittstelle und prüfe, dass Ollama nur `llama3.2:3b` oder `gemma4:e4b` annimmt, lokal `llama3.2:3b` voreinstellt und die Bestmarke nur der Prüfer setzt.
- [ ] 2.3 Prüfe an `agent_action`, dass Anbieter, Modell, Ausgang und Tokenzahl sichtbar sind und keine Hormonfelder vorkommen.

## Workflow follow-up

- Nicht implementieren, bis Schritt 2 ausdrücklich geöffnet ist. Das Tageslimit bleibt für Schritt 3 als Knappheit notiert.
