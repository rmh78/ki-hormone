# Design

## Context

Siehe proposal.md. Der Nahrungswert wird auf anderen Seeds gewählt als der Vergleich. Die Maße und Kontraste stehen fest, bevor die Tabelle entsteht.

## Goals / Non-Goals

**Goals:**

- Gruppe K überlebt auf den Kalibrier-Seeds etwa zur Hälfte.
- H2 und P2 prüfen die Energie-Regel mit Temperatur 0.6 statt 1.0.
- Dieselben Seeds 0 bis 99 vergleichen alle fünf Gruppen.

**Non-Goals:**

- D oder C an das Verhalten zu koppeln.
- Die Temperatur 1.0 aus H und P zu nehmen. Sie bleibt die ursprüngliche Hypothese.
- Die Ansicht um H2 und P2 zu erweitern.
- Die Voreinstellung `tokens_per_unit` 10000 zu ändern.

## Decisions

Überleben heißt: der Lauf erreicht die Obergrenze 150, `reason` ist `completed`. Die Suche beginnt bei 10000. Liegt die Zahl der Überlebenden darunter, wird verdoppelt, sonst halbiert, bis die Schwelle 50 von 100 überquert ist. Danach sucht sie binär, bis zwei benachbarte ganze Zahlen übrig sind. Gewählt wird der bewertete Wert mit dem kleinsten Abstand zu 50. Bei gleichem Abstand gilt der kleinere. Das Ergebnis ist 70835, mit 50 Überlebenden. Der Nachbar 70834 lässt 49 überleben.

H und H2 lesen die geloggten Zustände. P, P2 und K lesen überall 0.5. Die Energie-Regel gilt für H, P, H2 und P2. Über 40 Prozent des Startbudgets bleibt die Basis 0.3. Darauf oder darunter ist sie 1.0 für H und P und 0.6 für H2 und P2. K bleibt 0.3. Die Modelltemperatur folgt weiter der Basis plus dem Noradrenalin-Zuschlag, außer bei K.

Der Vergleich nutzt 70835, Budget 5000, Kosten 97, höchstens 150 Schritte, n=5, Seeds 0 bis 99. Kontraste sind nur H−P, P−K, H2−P2 und P2−K. Die Kurve zeigt für jeden Schritt von 0 bis 150 den Anteil der Seeds, deren abgeschlossene Schritte mindestens so hoch sind.

## Risks / Trade-offs

- [Mehr Nahrung verschiebt auch H und H2] → Das ist Absicht. Dieselben Kosten und dieselbe Nahrung gelten für alle fünf Gruppen.
- [0.6 ist eine zweite Hypothese, kein Ersatz] → H und P bleiben bei 1.0, damit beide Regeln in derselben Tabelle stehen.
