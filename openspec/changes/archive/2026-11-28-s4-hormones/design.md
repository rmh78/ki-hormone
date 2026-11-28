# Design

## Context

Siehe proposal.md. Dieser Schritt beobachtet die fünf Zustände. Er koppelt sie nicht an die Vorschläge. Die Energie-Regel und die Kontrollen bleiben der Vertrag für einen späteren Schritt und werden hier nicht angewandt.

## Goals / Non-Goals

**Goals:**

- Langsame, begrenzte, deterministische Zustände.
- Zwei Zeitskalen: der Prüfer für D, N, A und den Anstieg von C, der Held-out-Satz für S und das Absinken von C.
- Log und fünf beschriftete Kurven.

**Non-Goals:**

- Temperatur, Streuung, Neustart oder Mittelpunkte zu verändern.
- Ein biologisch geeichtes Differentialgleichungssystem.
- Archiv und Generationen.

## Decisions

Jeder Zustand liegt in `[0, 1]` und startet bei 0.5. Pro Schritt ändert sich ein Zustand um höchstens 0.05. S ist enger begrenzt, siehe unten.

Eine Verbesserung ist ein vom Prüfer angenommener Zuwachs in diesem Schritt. Eine bestätigte Verbesserung ist die Held-out-Bestätigung, die die 25 Prozent auszahlt. Ein Schritt ohne Held-out-Auswertung hat den Indikator 0.

`gain` ist der positive Radiuszuwachs der angenommenen Verbesserung, sonst 0. `prediction` startet bei 0. `delta = gain - prediction`.

- D bewegt sich um `clip(delta, -0.05, 0.05)`. Danach wird `prediction` zu `max(0, prediction + 0.2 * delta)`.
- N fällt um 0.03 bei einer angenommenen Verbesserung und steigt sonst um 0.03.
- Das Fehler-EMA startet bei 0 und hat Gewicht 0.1. Liegt `abs(delta)` strikt darüber, steigt A um 0.02, sonst fällt es um 0.02. Das EMA zieht erst danach nach: `ema + 0.1 * (abs(delta) - ema)`.
- sat startet bei 0.5 und ist ein EMA mit Gewicht 0.05 über den Indikator 1 oder 0. Erst zieht sat nach, dann bewegt sich S um höchstens 0.01 in Richtung des neuen sat, ohne über sat hinaus. Die Geduld `5 + round(20 * S)` wird nur geloggt.
- C steigt um 0.03, wenn das Budget nach Kosten und Nahrung unter dem Stand am Ende des vorigen Schritts liegt oder keine angenommene Verbesserung kam. Beide Auslöser zusammen zählen einmal. C fällt um 0.03 nur nach Held-out-Bestätigung. Liegt das Budget strikt unter `R = 0.40 * Startbudget`, kommen 0.02 dazu. Die Summe wird auf `[-0.05, 0.05]` begrenzt. Der erste Schritt vergleicht mit dem Startbudget. Nahrung umfasst den 75-Prozent-Anteil und die 25 Prozent, wenn sie in diesem Schritt ausgezahlt wurden.

Die tatsächlich verwendete Temperatur wird mitgeschrieben und nicht verändert.

## Später, nicht in diesem Schritt

Die räumliche Streuung wäre `sigma0 * (0.5 + N) * (T / 0.3)`. Die Energie-Regel setzt bei Budget über R die Temperatur 0.3 und bei Budget auf R oder darunter 1.0. Placebo, Ablation und die zustandsfreie Variante bleiben der spätere Vertrag.

## Risks / Trade-offs

- [Das Fehler-EMA startet bei 0, analog zur Vorhersage] → Der erste positive Betrag hebt A. Harald kann den Start tauschen, ohne die Richtung zu ändern.
- [Die Koeffizienten sind nicht gemessen] → Sie stehen nur hier.
