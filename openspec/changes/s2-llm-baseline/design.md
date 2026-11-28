# Design

## Context

Siehe proposal.md. Die Schleife aus Schritt 1 ruft `propose(state)` auf. Dieser Vorschlag wird nicht implementiert.

## Goals / Non-Goals

**Goals:**

- Groq Free Plan als Standard auf einem Rechner mit 8 GB RAM.
- Dieselbe Erzeugerschnittstelle für Groq und für ein kleines lokales Ollama.
- Echte Tokenzahlen und ein Backoff, der Minuten- und Tagesgrenzen unterscheidet.
- Kein Schlüssel im Repo.

**Non-Goals:**

- Tokenbudget, Hormone, Archiv, Generationen. Die Tagesgrenze wird nur notiert, damit Schritt 3 sie als Knappheit nutzen kann.
- Gemini aufrufen. Das ist ein späterer zweiter Stamm.
- Ein Modell herunterladen oder eine Karte hinterlegen.

## Decisions

- Standardanbieter `groq`, Basisadresse `https://api.groq.com/openai/v1`, Modell `openai/gpt-oss-20b`. Adresse und Modell sind konfigurierbar. Der Aufruf ist `POST /chat/completions`.
- Schlüssel nur aus `GROQ_API_KEY`. Ereignisse, Logs und Fehltexte dürfen höchstens sagen, dass der Schlüssel fehlt, nie seinen Wert. `.env` bleibt gitignoriert.
- Grenzen, gelesen am 28. November 2026 auf https://console.groq.com/docs/rate-limits in der Zeile `openai/gpt-oss-20b`: 30 RPM, 1.000 RPD, 8.000 TPM, 200.000 TPD. Die Seite nennt die Tabelle eine Zusammenfassung; die genaue Grenze einer Organisation steht in der Konsole. Dieselben vier Zahlen sind deshalb nur Defaults und einzeln überschreibbar.
- Die Modellseite nennt für denselben Modellnamen als Developer Plan 250.000 TPM und 1.000 RPM. Das ist nicht der Default dieses Versuchs. Der Default bleibt die Rate-Limits-Tabelle, die Harald als Free Plan genannt hat und die dort so steht.
- Grenzen gelten pro Organisation. Es zählt die Grenze, die zuerst erreicht wird. Cached Tokens zählen bei Groq nicht gegen RPM/RPD/TPM/TPD.
- Antwort-Header, soweit Groq sie beschreibt: `retry-after` nur bei 429, in Sekunden. `x-ratelimit-limit-requests` und `x-ratelimit-remaining-requests` sind die Tagesanfragen. `x-ratelimit-limit-tokens` und `x-ratelimit-remaining-tokens` sind die Tokens pro Minute. Die Reset-Header folgen derselben Zuordnung.
- Backoff: bei 429 mit `retry-after` genau so lange warten, plus einer kleinen zufälligen Zugabe. Ohne Header exponentiell warten, gedeckelt auf 60 Sekunden, und den Schritt höchstens dreimal wiederholen. Ist `x-ratelimit-remaining-requests` 0 oder die lokal gezählte Tagesmenge an Tokens erreicht TPD, endet der Lauf mit `provider_daily_limit` und fragt nicht weiter. Ein kurzes Minutenlimit wird gewartet.
- Tokenzähler: `prompt_tokens` und `completion_tokens` aus `usage`. Fehlt `usage`, wird keine Zahl geschätzt; der Schritt ist ein Fehler. Für die lokalen Grenzen werden gemeldete Cached-Tokens abgezogen. Die protokollierte Rohzahl bleibt die der Antwort, damit Schritt 3 sie abbuchen kann.
- Ollama bleibt Anbieter `ollama` an `http://127.0.0.1:11434`. Erlaubte Modelle: `llama3.2:3b` und `gemma4:e4b`. Voreinstellung ist `llama3.2:3b`, weil die Ollama-Bibliothek `gemma4:e4b` mit 6,6 bis 9,5 GB führt und das auf 8 GB neben dem Browser knapp ist oder nicht passt. `gemma4:e4b` bleibt wählbar. Ollama zieht in diesem Schritt kein weiteres Modell selbst.
- Sampling-Temperatur der Vergleichsbasis ist konfigurierbar, Voreinstellung 0.7. Das ist nicht die Politik-Temperatur 0.3 gegen 1.0 aus Schritt 4.
- Ein Parse-Fehler der Lage darf einmal wiederholt werden. Danach `agent_action` mit Ausgang `error` und keine Übernahme.
- Die Tagesgrenze von 200.000 Tokens und 1.000 Anfragen ist die spätere reale Knappheit für Schritt 3. Schritt 2 erzwingt sie nur als Stopp des Laufs, nicht als Tod und nicht als internes Konto.

## Risks / Trade-offs

- [Groq kann die Free-Tabelle ändern] → Die vier Zahlen sind Defaults. Die Konsole bleibt die Stelle, an der eine Organisation ihre echten Grenzen liest.
- [Der Satz über dem Tabellenkopf spricht von Developer-Plan-Basislimits, die Modellseite zeigt für den Developer Plan aber höhere Zahlen] → Der Default folgt der geprüften Tabellenzeile, nicht der Developer-Spalte der Modellseite.
- [`gemma4:e4b` passt auf 8 GB oft nicht] → Lokal voreingestellt ist `llama3.2:3b`.
- [8.000 TPM ist bei langen Prompts schneller erschöpft als 30 RPM] → Backoff behandelt das als Minutenlimit, das Tageslimit nicht.

## Open Questions

Keine, die den Standardanbieter ändern. Ob Gemini später eigene Grenzen braucht, entscheidet der Schritt, der den zweiten Stamm wirklich anbindet.
