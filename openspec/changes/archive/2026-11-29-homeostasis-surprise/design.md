# Design

## Decisions

Der Abbau ist `x += (0.5 - x) * (1 - 2^(-1/h))` und läuft vor den Ereignissen. Die Zeiten stehen in `Homeostasis`, nicht als Literale im Update.

N und A teilen sich das bestehende Fehler-EMA mit Gewicht 0.1 und lesen es vor dem Nachziehen. Ist das EMA 0 und der Fehler 0, bleibt N stehen. Ist das EMA 0 und der Fehler positiv, gilt die volle Verschiebung +0.03.

Der Deckel 0.05 gilt für den ereignisgetriebenen Anteil. Der Abbau kommt dazu.

## Consequences

Am Wert 1 zieht die Halbwertszeit 20 etwa 0.017 ab. Ein Cortisol-Schub von 0.03, den ein fallendes Budget fast jeden Schritt auslöst, setzt C danach wieder auf 1. Das wird gezeigt und nicht durch eine andere Halbwertszeit versteckt.
