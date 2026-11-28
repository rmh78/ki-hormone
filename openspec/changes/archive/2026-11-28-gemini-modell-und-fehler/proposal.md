# Proposal

## Why

Ein manueller Smoke-Test endete mit `gemini smoke failed: None`. Gemini antwortete für `gemini-3.6-flash` und `gemini-3.5-flash` mit HTTP 503 `UNAVAILABLE` („This model is currently experiencing high demand“). `gemini-3.1-flash-lite` antwortete. Jeder Status ab 400 wurde als unlesbar geschluckt, und das Ereignis trug kein Fehlerdetail.

## What Changes

- Das Gemini-Modell kommt aus `GEMINI_MODEL`, ungesetzt `gemini-3.1-flash-lite`. Groq nutzt `GROQ_MODEL`, ungesetzt `openai/gpt-oss-20b`.
- Ansicht und Ereignisstrom zeigen das Modell, das der Lauf tatsächlich verwendet.
- HTTP 500, 502, 503 und 504 werden mit begrenztem exponentiellem Backoff über die injizierbare Uhr wiederholt.
- Ein Nicht-2xx, das im Fehlschlag endet, trägt HTTP-Status, `error.status` und `error.message` im `detail`. Der Schlüssel und Antwort-Header bleiben draußen. Unlesbarer Modelltext bleibt `unreadable`.

## Capabilities

### New Capabilities

- Keine.

### Modified Capabilities

- `llm-generator`: Standardmodell, Umgebungsvariablen, Wiederholung bei 5xx und API-Fehlerdetail.
- `live-view`: Die Ansicht zeigt das Fehlerdetail eines Modellschritts.

## Impact

- `src/ki_hormone/llm.py`, die Faltung in Python und JavaScript, die Live-Ansicht und die README.
- Der noch offene Vorschlag für Generationen nennt als ungesetztes Stammmodell `gemini-3.1-flash-lite`.
- Kein echter Netzanbieter in den Tests. Der Smoke-Test bleibt manuell.
