# Design

## Context

Siehe proposal.md. Die Maße stehen fest, bevor die Tabelle entsteht. Nach dem Lauf kommt kein weiteres Maß dazu.

## Goals / Non-Goals

**Goals:**

- Der lokale Erzeuger kann pro Schritt eine feste Tokenzahl abbuchen, vor dem Futter.
- Knappheit und Referenz laufen über dieselben Seeds.
- H−P und P−K haben für jedes festgelegte Maß eine mittlere gepaarte Differenz und ein 95-%-Intervall.

**Non-Goals:**

- 25 Tokens je zusätzlicher Streuungseinheit.
- Andere Kontraste, p-Werte oder nachträglich gewählte Maße.
- Schrittkosten in der Live-Ansicht. Ungesetzt bleiben sie 0.

## Decisions

`RunConfig.local_step_cost` ist eine nichtnegative ganze Zahl, Voreinstellung 0. Nur der lokale Erzeuger bucht sie ab, und nur wenn das Konto offen ist. Die Abbuchung steht vor dem Futter. Die Temperatur des Schritts liest das Budget davor. Reicht das Restkonto nicht, stirbt der Agent ohne neuen Vorschlag, mit dem Restkonto. Das Futter bleibt `floor(delta_r * tokens_per_unit)`, 75 Prozent sofort, der Rest nach bestätigter Held-out-Auswertung.

Die Knappheit ist Budget 5000, Kosten 97, höchstens 150 Schritte, n=5, Seeds 0 bis 99. Die Referenz ist Budget 100000, Kosten 0, höchstens 80 Schritte, sonst gleich. 97 ist der festgelegte Mittelwert echter Gemini-Schritte, keine nachträgliche Schätzung aus dieser Tabelle.

Je Gruppe: Mittelwert und Stichprobenstreuung des besten bestätigten Held-out-Radius, der überlebten Schritte, des Todesanteils und des Endbudgets. Der Todesanteil ist der Mittelwert von 0 und 1. Das Endbudget ist der letzte Kontostand.

Die gepaarte Differenz ist der Mittelwert über die Seeds von H minus P und von P minus K. Je Kontrast und Maß zieht ein eigener `random.Random(20261128)` 10000 Stichproben mit Zurücklegen. Die Grenzen sind die sortierten Mittel an Index 250 und 9749, also je 250 Werte außerhalb.

## Risks / Trade-offs

- [Futter deckt die 97 Tokens] → Der Radiuszuwachs kann das Konto wieder füllen. Tod bleibt möglich, ist aber nicht erzwungen.
- [P und K bleiben nahe beieinander] → Das ist ein Ergebnis, keine Begründung für ein weiteres Maß.
