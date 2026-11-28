# Design

## Context

Siehe proposal.md. Die Zahlen, die der Auftrag nicht nennt, sind hier als umkehrbare Defaults festgehalten. Der Schritt wird nicht umgesetzt, bevor er geöffnet ist.

## Goals / Non-Goals

**Goals:**

- Ein nachrechenbares Konto.
- Einnahmen nur aus dem Prüfer, mit Kredit und Nachprüfung.
- Tod ohne negative Buchung.

**Non-Goals:**

- Hormone, Archiv, mehrere Agenten.
- Ein menschliches oder modellbasiertes Güteurteil.

## Decisions

- Startbudget `B0` ist eine positive ganze Zahl, Voreinstellung 100000 Tokens.
- `tokens_per_unit` ist eine positive ganze Zahl, Voreinstellung 10000. Die Belohnung eines Schritts ist `floor(delta_r * tokens_per_unit)`, wobei `delta_r` der Zuwachs des gültigen Radius gegen die letzte bestätigte Bestmarke ist. Ein nicht positiver Zuwachs bringt 0.
- Sofortkredit = `reward * 25 // 100`. Der Rest bleibt ausstehend. Bei einer Belohnung unter 4 ist der Sofortkredit 0 und der volle Betrag wartet auf die Nachprüfung.
- Die versteckte Nachprüfung rundet jede Koordinate auf das nächste Vielfache von `1e-6`, Gleichstand zur geraden Seite, und prüft mit Toleranz `1e-12`. Der Agent sieht weder die gerundeten Punkte noch diese Toleranz. Besteht die Lage den Vergleich mit der letzten bestätigten Bestmarke, wird der Rest ausgezahlt. Sonst wird der Sofortkredit abgezogen, mindestens bis 0, und die sichtbare Bestmarke kehrt auf die letzte bestätigte Lage zurück. Erreicht das Konto dabei 0, stirbt der Agent.
- Die Abbuchung ist `usageMetadata.totalTokenCount` bei Gemini. Bei einem ausdrücklich gewählten Groq-Aufruf ist sie `prompt_tokens` plus `completion_tokens` aus `usage`. Fehlt die jeweilige Angabe, wird der Aufruf als Fehler gebucht und nicht als Fortschritt gewertet. Es wird keine Tokenzahl geschätzt.
- Das Tageslimit aus Schritt 2 ist zusätzliche Knappheit. Für den Standardanbieter Gemini sind die ungesetzten Werte die Platzhalter aus Schritt 2: 10 Anfragen und 20000 Tokens pro Tag, gekennzeichnet als Platzhalter und nicht als Google-Quota. Für optionales Groq gelten dessen geprüfte Tabellenwerte, 1000 Anfragen und 200000 Tokens pro Tag, nur wenn dieser Anbieter gewählt ist. Ist die aktive Tagesgrenze ausgeschöpft, geht kein weiterer Modellaufruf hinaus, auch wenn das interne Budget positiv bleibt. Das Konto wird dadurch nicht auf null gesetzt und der Agent stirbt daran nicht. Ein Minutenlimit wird mit dem Backoff aus Schritt 2 überbrückt. Das interne Startbudget bleibt 100000, damit Körper und Anbietergrenze getrennt bleiben.
- Ein Aufruf, dessen Kosten das Restbudget übersteigen, wird nicht ausgeführt. Der Agent stirbt bei Budget 0. Reicht das Budget genau, wird abgebucht und der Agent stirbt danach, wenn nichts mehr übrig ist.
- Das Konto wird nie negativ.

## Risks / Trade-offs

- [Die versteckte Prüfung ist eine zweite Toleranz, kein eigener Datensatz] → Sie ist austauschbar, ohne die Kreditregel von 25 Prozent zu ändern.
- [Kleine Radiuszuwächse runden auf 0 Tokens] → Dann gibt es keine Einnahme, die Bestmarke kann trotzdem bestätigt werden.

## Open Questions

Ob die versteckte Menge später ein echter zurückgehaltener Testsatz werden soll, kann Harald tauschen. Die Kreditquote bleibt 25 Prozent.
