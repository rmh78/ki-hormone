# Design

## Context

Siehe proposal.md. Die frühere Festlegung hat jeden Schritt ohne Bestätigung als Indikator 0 gewertet. Dadurch fiel sat auf Durststrecken, und S zog nach unten, auch wenn jede tatsächliche Auswertung bestätigt war.

## Goals / Non-Goals

**Goals:**

- sat nur bei einer Auswertung bewegen.
- S weiter langsam auf sat zuziehen, auch in Schritten ohne Auswertung.

**Non-Goals:**

- Die Kopplung an Temperatur, Streuung oder Neustarts.
- Andere Hormone zu ändern.

## Decisions

Eine Held-out-Auswertung setzt den Indikator auf 1, wenn sie bestätigt, und auf 0, wenn sie nicht bestätigt. Das EMA-Gewicht bleibt 0.05. sat startet bei 0.5.

Ohne Auswertung bleibt sat der vorige Wert. S bewegt sich danach wie bisher um höchstens 0.01 in Richtung sat, ohne über sat hinaus. Ein Schritt ohne Auswertung kann S also weiter anheben, wenn sat darüber liegt, und weiter senken, wenn eine frühere nicht bestätigte Auswertung sat darunter gezogen hat. Er senkt sat selbst nicht.

Ein Tod vor der Auswertung ist keine Auswertung.

## Risks / Trade-offs

- [S kann auf einer langen Durststrecke stehen bleiben, während N und C steigen] → Das ist die Trennung der Zeitskalen.
