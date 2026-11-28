# Design

## Context

Siehe proposal.md. `propose()` bleibt die Schnittstelle. Normale Tests benutzen einen eingesetzten Transport und eine eingesetzte Uhr, keinen echten Netzanbieter.

## Goals / Non-Goals

**Goals:**

- Das Modell des Laufs kommt aus der Umgebung und erscheint im Ereignis und in der Ansicht.
- Kurze 5xx-Antworten werden über die injizierbare Uhr wiederholt.
- Ein endgültiger HTTP-Fehler nennt Status und Googles Fehlertext, ohne Schlüssel und ohne Header.

**Non-Goals:**

- Tokenbudget, Hormone, Archiv oder Generationen umsetzen.
- Free-Tier-Quoten neu festlegen oder einen echten Smoke-Lauf in CI aufnehmen.
- Die historische Archivfassung von Schritt 2 umschreiben.

## Decisions

- Auflösung des Modells: ein ausdrücklich übergebener Name gewinnt, sonst `GEMINI_MODEL` beziehungsweise `GROQ_MODEL`, sonst `gemini-3.1-flash-lite` oder `openai/gpt-oss-20b`. Eine leere Variable gilt als ungesetzt. Der Fake zeigt denselben Gemini-Namen, damit die Ansicht den konfigurierten Namen trägt.
- `gemini-3.1-flash-lite` ist der Default, weil ein manueller Abruf für `gemini-3.6-flash` und `gemini-3.5-flash` HTTP 503 `UNAVAILABLE` lieferte und `gemini-3.1-flash-lite` antwortete. Das ist keine neue Google-Quota.
- HTTP 500, 502, 503 und 504: höchstens drei Wartezeiten, `min(60, 2^Versuch) + 0.01` Sekunden, über `clock.sleep`. Danach `agent_action` mit dem Fehlerdetail und Ende des Laufs über `provider_error`. HTTP 400 und 403 werden nicht wiederholt.
- Das Detail ist `{HTTP-Status} {error.status}: {error.message}`, nur aus dem JSON-Körper. Fehlende Teile fallen weg. Der Schlüssel wird aus dem Text entfernt. Header werden nicht übernommen. Unlesbarer Modelltext bleibt das Detail `unreadable` und beendet den Lauf nicht.
- Die Ansicht legt `detail` in denselben Faltzustand wie das Python-Replay und zeigt ihn in der Zeile Meldung.

## Risks / Trade-offs

- [Ein anderes Projekt hat für `gemini-3.1-flash-lite` andere Verfügbarkeit] → `GEMINI_MODEL` stellt das Modell um, ohne den Code zu ändern.
- [Vier Versuche bei anhaltendem 503 verbrauchen lokale Anfragenzähler] → Die Obergrenze bleibt drei Wartezeiten, analog zur kurzen 429-Sperre.
