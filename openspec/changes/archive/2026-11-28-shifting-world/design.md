# Design

## Context

Siehe proposal.md. Die Hormonregeln bleiben. Ob N nach einem Wechsel steigt, wird gemessen und nicht eingebaut.

## Goals / Non-Goals

**Goals:**

- Eine deterministische Geometrie, die die beste alte Lösung um mindestens 30 Prozent entwertet.
- Dieselbe Kalibrierregel wie bisher, auf der neuen Aufgabe.
- Die festgelegten Kontraste, bevor die Tabelle entsteht.

**Non-Goals:**

- Einen Hebel für D oder C.
- Die Hormonregeln oder die Gruppen H2, P2 und H−S in diesem Vergleich.
- Den bisherigen Vergleich auf den Seeds 0 bis 99 zu verändern.

## Decisions

Regime 0 ist das Einheitsquadrat. Regime 1 bewertet die Mittelpunkte nach einer Streckung mit Faktor 2 um (0.5, 0.5). Der Prüfer bleibt der Richter. Der lokale Erzeuger verschiebt weiter die ungestreckten Mittelpunkte. Sein Zufallsstrom legt den Zeitplan nicht fest.

Der Versatz ist eine ganze Zahl von −10 bis 10 aus `Random(seed + 50003)`. Der erste Wechsel liegt bei Schritt 40 plus Versatz, danach alle 40 Schritte. Gestartet wird in Regime 0. Der Prompt nennt den aktuellen Bestwert und kein Wort über den Wechsel.

Beim Wechsel wird der Bestwert der bisherigen Mittelpunkte im neuen Regime neu gesetzt. Die bestätigte Nahrungsmarke derselben Mittelpunkte ebenfalls. Der Held-out-Satz bleibt derselbe, seine Radien werden im aktuellen Regime gemessen.

Die Erholung eines Wechsels mit positivem Vorwert ist die Zahl der folgenden Schritte, bis der Bestwert 80 Prozent dieses Vorwerts erreicht. Sonst läuft sie bis zum nächsten Wechsel oder bis zur Obergrenze, auch über den Tod hinaus. Ein Seed ohne solchen Wechsel bekommt die Obergrenze. Der Regime-Score ist der Mittelwert des Bestwerts am Ende der ausgeführten Schritte.

Die Kalibrierung sucht `tokens_per_unit` wie bisher, Gruppe K, Seeds 1000 bis 1099, Budget 5000, Kosten 97, Obergrenze 200. Der Vergleich nutzt diesen Wert auf den Seeds 3000 bis 3199. Bootstrap wie bisher, Seed 20261128, 10000 Ziehungen, Indizes 250 und 9749.

## Risks / Trade-offs

- [Regime 1 wirft randständige Packungen aus dem Quadrat] → Die Erholung ist dann ein echtes Suchproblem, kein kleiner Schritt.
- [Held-out in Regime 1 ist leicht, weil Zufallslagen nach der Streckung schlecht sind] → Der Regime-Score hängt nicht am Held-out. Der Radius bleibt das alte Maß.
- [Zensierte Erholung nach dem Tod zählt die restliche Frist] → Ein früher Tod sieht dadurch nicht wie eine schnelle Erholung aus.
