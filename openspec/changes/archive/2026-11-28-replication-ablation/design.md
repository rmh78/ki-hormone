# Design

## Context

Siehe proposal.md. Seeds, Maße und Kontraste stehen fest, bevor die Tabelle entsteht.

## Goals / Non-Goals

**Goals:**

- H minus P auf 200 frischen Seeds wiederholen.
- N, A und S einzeln in der Politik auf 0.5 halten.
- Neustarts und Streuung je Gruppe zeigen, ohne ein neues Ergebnismaß daraus zu machen.

**Non-Goals:**

- Einen Hebel für D oder C.
- H2, P2 oder einen Kontrast P minus K in dieser Tabelle.
- Die Nahrung neu zu kalibrieren.

## Decisions

Die Ökonomie ist die festgeschriebene: Budget 5000, Kosten 97, `tokens_per_unit` 70835, höchstens 150 Schritte, n=5. Die Seeds sind 2000 bis 2199.

H−N, H−A und H−S heißen im Protokoll HN, HA und HS. Sie lesen wie H, mit einer Ausnahme: der genannte Politikwert ist 0.5. Die geloggten Zustände laufen weiter. Die Energie-Regel bleibt die von H, also 1.0 auf oder unter der Schwelle. Die Geduld der Politik von H−S ist damit 15.

Ein Geduld-Neustart ist ein Schritt, für den `should_restart` wahr ist. `hormone_state` trägt das als `restart`. Die Gruppenzahl ist der Mittelwert der Neustart-Zählung je Seed. Die Streuung eines Seeds ist der Mittelwert der geloggten `sigma`-Werte. Beide bekommen Mittelwert und Stichprobenstreuung, kein eigenes Intervall.

Die Kontraste sind nur H−P, H−(H−N), H−(H−A) und H−(H−S). Bootstrap wie bisher: 10000 Ziehungen, Seed 20261128, Indizes 250 und 9749, je Kontrast und Maß ein eigener Strom. Die vier Maße bleiben Radius, Schritte, Todesanteil und Endbudget.

## Risks / Trade-offs

- [Ein Hormon wirkt nur über die anderen mit] → Die Ablation hält einen Politikwert fest und lässt die übrigen laufen. Ein Unterschied kann also auch daher kommen, dass sich die übrigen Zustände anders entwickeln.
- [Neustarts und Streuung erklären, sie prüfen nicht] → Sie stehen in der Gruppentabelle und bekommen keinen Kontrast.
