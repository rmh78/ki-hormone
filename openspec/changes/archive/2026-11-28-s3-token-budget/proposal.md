# Proposal

## Why

Der Agent braucht einen Körper. Tokens sind die begrenzte Ressource, und nur bestätigter Fortschritt füllt sie auf. Ohne dieses Konto gibt es keinen Tod bei null und keine spätere Risiko-Regel.

## What Changes

- Ein Tokenbudget. Jeder Modellaufruf bucht die gemeldeten Tokens ab.
- Einnahmen nur nach einem größeren gültigen Radius des Prüfers. 25 Prozent werden sofort gutgeschrieben, der Rest erst nach einer versteckten Nachprüfung.
- Scheitert die Nachprüfung, wird der Kredit zurückgebucht und die Bestmarke auf die letzte bestätigte Lage zurückgesetzt.
- Bei Budget 0 stirbt der Agent. Die Ansicht zeigt den Budgetverlauf.

## Capabilities

### New Capabilities

- `token-budget`: Konto, Kredit, versteckte Bestätigung und Tod bei null.

### Modified Capabilities

- `event-stream`: Ereignisse für Abbuchung, Kredit, Bestätigung und Tod.
- `live-view`: Eine Kurve des Budgets neben dem Radius.

## Impact

- Baut auf dem Modellerzeuger aus Schritt 2 auf. Standard ist Gemini. Schritt 1 bleibt ohne Budget.
- Abgebucht wird `usageMetadata.totalTokenCount` der Gemini-Antwort, und bei einem optionalen Groq-Aufruf die dortige `usage`-Summe.
- Das konfigurierte Tageslimit aus Schritt 2 ist eine reale Knappheit neben dem internen Konto. Solange es der Platzhalter ist, sind das 10 Anfragen und 20000 Tokens pro Tag. Es stoppt weitere Aufrufe, setzt das Konto aber nicht auf null und löst allein keinen Tod aus.
- Die Höhe der Belohnung ist eine einstellbare Umrechnung von Radiuszuwachs in Tokens.
- Noch keine Hormone und keine Generationen.

## Done When

Der Schritt ist fertig, wenn ein skriptierter Lauf Abbuchung, den 25-Prozent-Kredit, Bestätigung oder Rückbuchung, den Tod bei null und eine Live-Kurve zeigt, die mit dem Konto übereinstimmt. Weder ein Mensch noch das Sprachmodell setzt die Einnahme fest.
