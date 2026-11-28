# Design

## Context

Siehe proposal.md. Die Schleife aus Schritt 1 ruft `propose(state)` auf. Die Umsetzung hängt Gemini, Groq, Ollama und einen Fake an diese Schnittstelle. Normale Tests benutzen keinen echten Netzanbieter.

## Goals / Non-Goals

**Goals:**

- Gemini Free Tier als Standard, mit einem Modell, dessen Ein- und Ausgabe Google als kostenlos ausweist.
- Dieselbe Erzeugerschnittstelle für Gemini, optionales Groq und lokales Ollama.
- Echte Tokenzahlen aus der Antwort und ein Backoff, der kurze und tägliche Sperren unterscheidet.
- Kein Schlüssel im Repo und keine erfundenen Google-Grenzen.

**Non-Goals:**

- Tokenbudget, Hormone, Archiv und Generationen bauen. Das Tageslimit wird nur so notiert, dass Schritt 3 es als Knappheit nutzen kann.
- Ein Grok-Modell. Es ist nicht vorgesehen.
- Free-Tier-Zahlen aus AI Studio raten oder aus Foren übernehmen.

## Decisions

- Standardanbieter `gemini`. Modell `gemini-3.6-flash`. Auf https://ai.google.dev/gemini-api/docs/pricing, gelesen am 28. November 2026, ist die Standard-Ein- und Ausgabe dieses Modells im Free Tier „Free of charge“. Google nennt es das vorherige Flash-Modell, das Geschwindigkeit und multimodale Aufgaben ausbalanciert. `gemini-3.8-flash` ist dort ebenfalls kostenlos, wird aber als das intelligenteste Flash für lange Agentenläufe beschrieben und ist deshalb nicht der Default. Der Modellname bleibt konfigurierbar.
- Aufruf `POST https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent`, wie in der GenerateContent-Doku.
- Schlüssel nur aus `GEMINI_API_KEY`. Die offizielle Bibliothek liest auch `GOOGLE_API_KEY` und bevorzugt sie, wenn beide gesetzt sind. Dieser Versuch liest nur `GEMINI_API_KEY`, damit ein fremder Google-Schlüssel den Lauf nicht still übernimmt. Der Wert steht nicht im Repo, in Ereignissen, Logs oder Fehltexten. `.env` bleibt gitignoriert.
- https://ai.google.dev/gemini-api/docs/rate-limits nennt als übliche Dimensionen RPM, Input-TPM und RPD, dazu bei manchen Modellen ein Token-Tageslimit. Dieselbe Seite sagt, die konkreten Grenzen hängen vom Projekt ab und sind in AI Studio zu sehen. Für `gemini-3.6-flash` steht dort keine Free-Tier-Zahl. Deshalb sind RPM, RPD und Tokens pro Tag nur lokale, konfigurierbare Deckel. Ungesetzt sind sie die Platzhalter 2, 10 und 20000, und `limits_are_placeholders` ist wahr. Das sind keine Google-Quoten. Wer die Zahlen aus AI Studio einträgt, setzt das Flag auf falsch.
- Backoff: bei HTTP 429 mit `Retry-After` diese Sekunden warten, plus einer kleinen zufälligen Zugabe. Ohne Header exponentiell warten, gedeckelt auf 60 Sekunden, höchstens dreimal für eine kurze Sperre. Ist `Retry-After` länger als 60 Sekunden, oder ist der lokale Zähler bei RPD oder Tokens pro Tag angekommen, endet der Lauf mit `provider_daily_limit` und fragt nicht weiter.
- Tokenzähler: `usageMetadata.totalTokenCount` aus der GenerateContent-Antwort. Mitprotokolliert werden `promptTokenCount`, `candidatesTokenCount` und, wenn vorhanden, `thoughtsTokenCount`. Fehlt `usageMetadata`, wird nichts geschätzt; der Schritt ist ein Fehler. `totalTokenCount` ist die Summe aus Prompt, Werkzeug-Prompt, Thoughts und Antwort, laut der Feldbeschreibung der API.
- Groq bleibt Anbieter `groq`, nur wenn er ausdrücklich gewählt wird. Modell voreingestellt `openai/gpt-oss-20b`, Schlüssel `GROQ_API_KEY`. Seine Tabellenwerte vom 28. November 2026 bleiben die Defaults dieses optionalen Anbieters: 30 RPM, 1000 RPD, 8000 TPM, 200000 TPD, einzeln überschreibbar. Er ist nicht der Standard.
- Ollama bleibt Anbieter `ollama` an `http://127.0.0.1:11434` mit `llama3.2:3b`. Auf 8 GB ist das das passende lokale Modell. Ollama zieht in diesem Schritt kein Modell selbst.
- Sampling-Temperatur der Vergleichsbasis ist konfigurierbar, Voreinstellung 0.7. Das ist nicht die Politik-Temperatur aus Schritt 4.
- Ein Parse-Fehler der Lage darf einmal wiederholt werden. Danach `agent_action` mit Ausgang `error` und keine Übernahme.
- Das konfigurierte Tageslimit, solange es ein Platzhalter oder ein aus AI Studio übernommener Wert ist, ist die spätere Knappheit für Schritt 3. Schritt 2 stoppt den Lauf, es gibt kein internes Konto und keinen Tod.

## Risks / Trade-offs

- [Die Platzhalter sind absichtlich niedrig] → Ein vergessener Austausch bremst den Lauf, statt ein unbekanntes Projektlimit zu überziehen. Die Ereignisse sagen, dass es Platzhalter sind.
- [`gemini-3.6-flash` kann aus dem Free Tier fallen] → Der Modellname ist konfigurierbar. Die Preisquelle steht im Vorschlag.
- [Groq bleibt ungenutzt, wenn die Anmeldung weiter scheitert] → Der Anbieter ist optional und nicht der Standard.

## Open Questions

Welche RPM, RPD und Tokens pro Tag AI Studio für Haralds Projekt und `gemini-3.6-flash` zeigt, kann nur er dort ablesen. Die Platzhalter bleiben, bis diese drei Zahlen eingesetzt sind.
