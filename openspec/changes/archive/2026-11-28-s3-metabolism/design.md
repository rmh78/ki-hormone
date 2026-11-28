## Context

Schritt 3 ist bereits gemergt. Diese Folge ändert die Abrechnung, nicht den Prüfer.

## Goals

- Der Stoffwechsel bleibt ehrlich: verbrauchte Tokens sind weg, ungenutzte Reservierung kommt zurück.
- Wer sich einen echten Fortschritt leistet, überlebt den Schritt.
- Der Held-out-Satz ist fest und vom Lauf getrennt.

## Decisions

- Die Reservierung ist die Zahl der durch Leerzeichen getrennten Wörter des Prompts plus `maxOutputTokens` 256. Das ist kein Anbieter-Tokenizer. Dieselbe Obergrenze geht im Aufruf mit.
- Fehlt `usageMetadata`, bleibt die Reservierung. Ein Aufruf, der vor einer Antwort scheitert, gibt die Reservierung zurück.
- Liegt die gemeldete Zahl über der Reservierung, wird der Unterschied bis 0 nachgebucht.
- Der Sofortanteil ist `reward * 75 // 100`. Der Rest verfällt, wenn der Held-out-Satz nicht bestätigt. Es gibt keine Rückbuchung des Sofortanteils.
- Der Held-out-Satz sind drei Aufgaben. Seeds 1000003, 1000004 und 1000005, dieselbe Ziehung wie der Zufallserzeuger, dieselbe `n`. Bestätigt heißt: der Kandidatenradius ist größer als der größte dieser drei Radien.
- Die y-Achse umfasst die sichtbaren Kontostände mit etwas Rand. Nulllinie und Startbudget werden gezeichnet, wenn sie in diesem Bereich liegen, und stehen immer in der Legende. Es gibt kein Zoom.

## Risks

- Der Vergleich mit dem größten Held-out-Radius ist die festgelegte Bestätigung. Zufallslagen für n=5 sind meist klein, deshalb besteht eine erste brauchbare Packung oft.
