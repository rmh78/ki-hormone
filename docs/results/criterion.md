# Vorab-Kriterium

Festgelegt vor dem ersten Lauf auf den Seeds 4000 bis 4199 und 5000 bis 5199. Dieser Text wird danach nicht geändert.

## Welt

Gegenläufige Regime, Modus opposed. Energie-Regel aus. Startbudget 5000, Schrittkosten 97, tokens_per_unit 70835, n=5, Obergrenze 200. Der Wechselplan ist der bisherige.

## Gruppen

H liest die Hormone, Basis 0.45. P liest 0.5, Basis 0.3. Die festen Temperaturen sind 0.1, 0.2, 0.3, 0.5, 0.7 und 1.0. A1 startet bei 0.5, multipliziert bei Annahme mit 1.5 und sonst mit 1.5 hoch −1/4, Grenzen 0.1 und 1.2. A2 ist UCB1 auf den Armen 0.2, 0.5 und 0.9. Jeder Arm wird einmal zuerst gezogen. Die Belohnung ist der vom Prüfer angenommene Radiuszuwachs, sonst 0. Der Bonus ist die Wurzel aus 2 ln n / n_i. H−N, H−A und H−S lesen den genannten Wert als 0.5 und sonst wie H, ebenfalls mit Basis 0.45. D und C haben keinen Hebel.

## Maße

Radius, Schritte, Todesanteil, Endbudget, Regime und Erholung, wie in der wechselnden Welt. Höher ist besser bei Radius, Schritten, Endbudget und Regime. Niedriger ist besser bei Todesanteil und Erholung.

## Gegner

In jedem Seed-Block getrennt: die beste feste Temperatur ist die mit dem höchsten mittleren Regime-Score. Die beste adaptive Regel ist A1 oder A2, ebenfalls nach dem mittleren Regime-Score.

## Urteil

Die Hormone gelten nur dann als gestützt, wenn H in beiden Blöcken die beste feste Temperatur und die beste adaptive Regel in mindestens drei der sechs Maße schlägt. Ein Schlag zählt nur, wenn das gepaarte 95-%-Intervall von H minus Gegner die 0 nicht enthält und auf der günstigen Seite liegt. 10000 Ziehungen, Seed 20261128, Indizes 250 und 9749. Sonst heißt das Ergebnis nicht gestützt. Die Ablationen gehören zum Bericht und nicht zum Urteil.
