# Design

## Context

Siehe proposal.md. Die Richtung der Hormone und die Energie-Regel sind der Vertrag. Die Koeffizienten unten sind der Default, den die Umsetzung benutzt, bis Harald sie tauscht. Dieser Schritt wird nicht implementiert, bevor er geöffnet ist.

## Goals / Non-Goals

**Goals:**

- Langsame, begrenzte, deterministische Zustände.
- Eine Energie-Regel mit gleicher Erwartung und höherer Streuung.
- Drei Kontrollen, die sich nur in der genannten Kopplung unterscheiden.

**Non-Goals:**

- Ein biologisch geeichtes Differentialgleichungssystem.
- Archiv und Generationen.

## Decisions

Jeder Zustand liegt in `[0, 1]` und startet bei 0.5, sofern kein Sollwert aus Schritt 5 etwas anderes vorgibt. Pro Schritt ändert sich ein Zustand um höchstens 0.05.

Default-Update nach einem geprüften Schritt, `gain` ist der positive Radiuszuwachs oder 0, `prediction` startet bei 0:

- `delta = gain - prediction`
- D bewegt sich um `clip(delta, -0.05, 0.05)` auf `[0, 1]` zu. Weil Radiuszuwächse klein sind, ist die Bewegung klein. Das ist Absicht.
- `prediction` wird zu `max(0, prediction + 0.2 * delta)`.
- N steigt um 0.03 ohne Verbesserung und fällt um 0.03 mit Verbesserung.
- S ändert sich in diesem Default nicht von selbst. Die Geduld ist `5 + round(20 * S)` Schritte ohne Verbesserung, bevor ein Zufallsneustart erlaubt ist.
- A steigt um 0.02, wenn `abs(delta)` über dem gleitenden Mittel der letzten Fehler liegt, sonst fällt es um 0.02. Das Mittel ist ein EMA mit Gewicht 0.1.
- C steigt um 0.03, wenn das Budget gegenüber dem vorigen Schritt gesunken ist oder keine Verbesserung kam, und fällt um 0.03 nach einer bestätigten Verbesserung.

Die räumliche Streuung der Vorschläge ist `sigma0 * (0.5 + N) * (T / 0.3)`. `sigma0` ist die Streuung aus Schritt 1.

Energie-Regel: `R = 0.40 * Startbudget`. Budget `> R` setzt die Politik-Temperatur auf 0.3, Budget `<= R` auf 1.0. Der geplante Verbrauch eines Schritts ist `μ * f`. Bei Temperatur 0.3 ist `f` gleichverteilt in `[0.85, 1.15]`, bei 1.0 in `[0.40, 1.60]`. Beide haben den Erwartungswert 1. Über 50 Schritte ist der erwartete Verbrauch `50 * μ`. Die Varianz von `f` und die räumliche Streuung sind bei 1.0 höher.

Kontrollen, gleicher Seed:

- Placebo: Hormone werden fortgeschrieben und geloggt, die Politik liest die Konstanten 0.5. Die Energie-Regel bleibt aktiv. Die Vorschläge gleichen einem Lauf, der die Hormone nie liest.
- Ablation: das genannte Hormon bleibt auf 0.5 und wird nicht gelesen. Die anderen wirken weiter.
- Ohne Zustandsabhängigkeit: Temperatur fest 0.3, Energie-Regel aus, Hormone werden nicht gelesen.

## Risks / Trade-offs

- [Die Koeffizienten sind nicht gemessen] → Sie stehen nur hier. Die Spec bindet Richtung, Grenze, R und die beiden Temperaturen.
- [Placebo behält die Energie-Regel] → Die Bedingung ohne Zustandsabhängigkeit schaltet beides ab, damit die beiden Fragen getrennt bleiben.

## Open Questions

Ob D auf den Roh-Zuwachs oder auf eine normierte Überraschung reagieren soll, kann Harald am Koeffizienten tauschen, ohne R oder die Kontrollen anzufassen.
