# Tasks

## 1. Konto

- [ ] 1.1 Implementiere Abbuchung, 25-Prozent-Kredit und Restzahlung als reines Konto und prüfe die Ganzzahlrechnung an festen Radiuszuwächsen, inklusive einer Belohnung unter 4 Tokens.
- [ ] 1.2 Implementiere die versteckte Nachprüfung mit Rundung auf `1e-6` und Toleranz `1e-12` und prüfe, dass ein Fehlschlag den Kredit zurückbucht und die Bestmarke zurücksetzt.

## 2. Tod und Ansicht

- [ ] 2.1 Prüfe, dass ein zu teurer Aufruf nicht ausgeführt wird, das Konto nie negativ wird und bei 0 ein `agent_died` den Lauf beendet.
- [ ] 2.2 Prüfe, dass eine ausgeschöpfte Tagesgrenze weitere Aufrufe sperrt, ohne das interne Budget auf null zu setzen oder `agent_died` auszulösen. Für Gemini ist die ungesetzte Grenze der Platzhalter von 10 Anfragen und 20000 Tokens. Ein Minutenlimit wird mit Backoff überbrückt.
- [ ] 2.3 Zeichne den Budgetverlauf in der Ansicht und prüfe an einem Protokoll, dass die Kurve dieselben Kontostände zeigt wie die Ereignisse.

## Workflow follow-up

- Erst umsetzen, wenn Schritt 3 ausdrücklich geöffnet ist.
