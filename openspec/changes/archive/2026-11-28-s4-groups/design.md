# Design

## Context

Siehe proposal.md. Die Kopplungen sind die sieben Festlegungen. Was dort nicht steht, bekommt keinen Hebel.

## Goals / Non-Goals

**Goals:**

- H gegen P isoliert die Hormone. P gegen K isoliert die Energie-Regel.
- Dieselbe Historie und derselbe Seed ergeben dieselben Vorschläge.

**Non-Goals:**

- Ablation einzelner Hormone.
- Ein Effekt von D oder C auf Temperatur, Streuung oder Neustart.
- μ an die Reservierung zu koppeln.
- Dem lokalen Erzeuger künstliche Tokenkosten zu geben.

## Decisions

Die Politik liest bei H die geloggten Zustände und bei P und K überall 0.5. Die Energie-Regel gilt für H und P: Temperatur-Basis 0.3, wenn das Budget strikt über `R = 0.40 * Startbudget` liegt, und 1.0 auf oder unter R. K hat keine Energie-Regel und die feste Temperatur 0.3.

Die lokale Streuung ist `sigma0 * (0.5 + N) * (0.5 + A) * (T / 0.3)` mit `sigma0 = 0.035` und der Energie-Basis T. Das ist 0.5-fach bis 1.5-fach über A, wenn N und T neutral sind. N ändert die Modelltemperatur nicht über die Streuung, sondern nur als `clamp(T + 0.4 * (N - 0.5), 0.1, 1.2)`. Bei K entfällt dieser Zuschlag.

Die Geduld ist `5 + round(20 * S)` der Politik, nicht des Logs. Steht eine Bestpackung und sind seit der letzten angenommenen Verbesserung mindestens so viele Schritte vergangen, ist der nächste Vorschlag ein Neustart. Lokal ist das eine neue Zufallslage aus dem Zufallsstrom des Laufs. Beim Modell fällt die bisherige Bestpackung aus dem Prompt, und der Prompt nennt eine seed-abhängige Zufallslage als frischen Start. Der Zähler beginnt danach neu.

μ startet bei 100. Nach jedem Schritt kommt die in diesem Schritt tatsächlich abgebuchte Tokenzahl dazu, nach einer Rückgabe der Reservierung also 0. μ ist der Mittelwert der letzten bis zu fünf solcher Werte. Die Reservierung bleibt `Wörter des Prompts + 256`.

Der Gruppenvergleich nutzt den lokalen Erzeuger, dasselbe Startbudget und 20 Seeds. Maße sind der beste bestätigte Held-out-Radius, die überlebten Schritte und der Anteil der Tode, je Gruppe als Mittelwert und Streuung. Weil der lokale Erzeuger nichts abbucht, bleibt das Budget über R. P und K fallen dort zusammen. Die Energie-Regel wird am Modellerzeuger geprüft, sobald das Budget R erreicht.

## Risks / Trade-offs

- [P und K sind im lokalen Vergleich gleich] → Das ist die Folge aus fehlender Abbuchung und dem festen Startbudget. Ein Sollverbrauch für den lokalen Erzeuger wäre eine neue Festlegung.
- [D und C haben keinen Hebel] → Für sie ist keine Kopplung festgelegt.
