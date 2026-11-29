# Design

## Decisions

Die beste feste Temperatur und die beste adaptive Regel werden je Block nach dem mittleren Regime-Score gewählt. Ein Schlag zählt nur auf der günstigen Seite des Intervalls. Die Ablationen werden berichtet und entscheiden das Urteil nicht.

A1 startet bei 0.5. A2 zieht 0.2, 0.5 und 0.9 je einmal, danach UCB1. Die Belohnung ist der angenommene Radiuszuwachs.

H nutzt die Basis 0.45, damit der Hormonfaktor etwa 0.11 bis 1.01 abdeckt. P bleibt bei 0.3.

## Consequences

Das Kriterium kann nicht gestützt ergeben. Das ist ein gültiges Ergebnis und wird nicht nachgezogen.
