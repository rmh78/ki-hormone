## Why

Harald hat die offenen Fragen zum Tokenbudget entschieden. Der Preis vor der Antwort ist eine Reservierung, der Sofortanteil ist 75 Prozent, und die restlichen 25 Prozent hängen an einem echten Held-out-Satz.

## What Changes

- Vor dem Aufruf wird die Reservierung abgezogen. Danach gilt die gemeldete Tokenzahl, der Rest kommt zurück. Passt die Reservierung nicht ins Konto, stirbt der Agent, ohne dass der Aufruf startet.
- Im selben Schritt: Kosten, dann der 75-Prozent-Anteil, dann die Todesprüfung. Der 25-Prozent-Anteil zählt davor nicht und wird nicht zurückgebucht.
- Beide Versuche eines unlesbaren Schritts werden abgerechnet.
- Die Budgetkurve skaliert auf den sichtbaren Bereich und zeigt Tod und Startbudget als Legende.
- Drei feste Held-out-Aufgaben entscheiden über die 25 Prozent. Ihre Lagen stehen nicht im Prompt.

## Impact

- `token-budget`, `live-view`, `event-stream`
