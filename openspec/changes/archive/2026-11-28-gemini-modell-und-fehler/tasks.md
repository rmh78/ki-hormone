# Tasks

## 1. Modell

- [x] 1.1 Lies das Gemini-Modell aus `GEMINI_MODEL` und das Groq-Modell aus `GROQ_MODEL`. Ungesetzt ist Gemini `gemini-3.1-flash-lite`.
- [x] 1.2 Prüfe mit einem Fake, dass Anfrage und `agent_action` den Default und einen gesetzten Namen zeigen.

## 2. Fehler

- [x] 2.1 Wiederhole HTTP 500, 502, 503 und 504 mit begrenztem exponentiellem Backoff über die injizierbare Uhr.
- [x] 2.2 Lege bei einem endgültigen Nicht-2xx HTTP-Status, `error.status` und `error.message` in `detail`. Der Schlüssel und Header bleiben draußen. Unlesbarer Modelltext bleibt `unreadable`.
- [x] 2.3 Zeige `detail` in der Ansicht und prüfe, dass Python und JavaScript denselben Faltzustand erzeugen.

## Workflow follow-up

- Mit `openspec validate --all --strict` prüfen und den Change danach archivieren.
