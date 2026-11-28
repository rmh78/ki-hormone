# Wechselnde Welt

Seeds 3000 bis 3199. Startbudget 5000, Schrittkosten 97, tokens_per_unit 110042, Obergrenze 200, n=5. Regime 0 ist das Einheitsquadrat. Regime 1 streckt die Mittelpunkte mit Faktor 2 um (0.5, 0.5); der Prüfer bewertet diese Lage. Der erste Wechsel liegt bei Schritt 40 plus einem Versatz von −10 bis 10, danach alle 40 Schritte. Der Versatz kommt aus Random(seed + 50003) und steht nicht im Prompt. Nahrung und Held-out nutzen das aktuelle Regime. Der Bestwert wird beim Wechsel neu bewertet. Der Regime-Score ist der Mittelwert des Bestwerts am Ende jedes ausgeführten Schritts. Die Erholung ist die Zahl der Schritte nach einem Wechsel, bis 80 Prozent des Vor-Wechsel-Werts wieder erreicht sind, höchstens bis zum nächsten Wechsel oder bis zur Obergrenze. Ohne auswertbaren Wechsel gilt die Obergrenze. Kontraste sind H minus P, H minus K, P minus K, H minus H−A und H minus H−N. Das 95-%-Intervall kommt aus 10000 Bootstrap-Ziehungen mit Seed 20261128, Grenzen an den sortierten Indizes 250 und 9749. D und C haben keinen Hebel. N und A um die Wechsel stehen in `regime-hormones.svg`. Weitere Maße und Kontraste sind nicht enthalten.

| Gruppe | Radius | Schritte | Todesanteil | Endbudget | Regime | Erholung |
| --- | --- | --- | --- | --- | --- | --- |
| H | 0.134328 ± 0.030478 | 182.79 ± 25.08 | 0.5050 ± 0.5012 | 1086.54 ± 1420.39 | -0.042610 ± 0.045324 | 39.84 ± 12.96 |
| P | 0.130288 ± 0.033663 | 180.56 ± 28.48 | 0.5350 ± 0.5000 | 1076.66 ± 2653.49 | -0.043393 ± 0.044385 | 39.38 ± 12.84 |
| K | 0.134428 ± 0.028641 | 183.76 ± 25.08 | 0.4850 ± 0.5010 | 1142.15 ± 2644.80 | -0.041690 ± 0.043266 | 39.62 ± 13.40 |
| H−N | 0.133293 ± 0.033519 | 182.41 ± 26.23 | 0.5050 ± 0.5012 | 1072.03 ± 1385.51 | -0.045442 ± 0.046987 | 39.74 ± 12.43 |
| H−A | 0.127188 ± 0.031952 | 179.19 ± 26.46 | 0.6200 ± 0.4866 | 1679.33 ± 6174.29 | -0.046788 ± 0.043275 | 40.48 ± 12.82 |

| Kontrast | Maß | Mittlere gepaarte Differenz | 95-%-Intervall |
| --- | --- | --- | --- |
| H−P | Radius | 0.004040 | [0.000687, 0.007467] |
| H−P | Schritte | 2.23 | [-0.52, 5.00] |
| H−P | Todesanteil | -0.0300 | [-0.0950, 0.0350] |
| H−P | Endbudget | 9.88 | [-416.94, 289.72] |
| H−P | Regime | 0.000783 | [-0.003696, 0.005160] |
| H−P | Erholung | 0.45 | [-0.88, 1.80] |
| H−K | Radius | -0.000100 | [-0.003455, 0.003160] |
| H−K | Schritte | -0.97 | [-3.83, 1.89] |
| H−K | Todesanteil | 0.0200 | [-0.0500, 0.0850] |
| H−K | Endbudget | -55.61 | [-480.49, 224.63] |
| H−K | Regime | -0.000921 | [-0.005317, 0.003401] |
| H−K | Erholung | 0.22 | [-1.19, 1.62] |
| P−K | Radius | -0.004140 | [-0.006391, -0.002252] |
| P−K | Schritte | -3.20 | [-4.91, -1.71] |
| P−K | Todesanteil | 0.0500 | [0.0200, 0.0850] |
| P−K | Endbudget | -65.48 | [-102.50, -32.07] |
| P−K | Regime | -0.001703 | [-0.002573, -0.000917] |
| P−K | Erholung | -0.23 | [-0.79, 0.25] |
| H−(H−A) | Radius | 0.007140 | [0.003919, 0.010444] |
| H−(H−A) | Schritte | 3.60 | [0.93, 6.29] |
| H−(H−A) | Todesanteil | -0.1150 | [-0.1850, -0.0500] |
| H−(H−A) | Endbudget | -592.79 | [-1524.90, 156.31] |
| H−(H−A) | Regime | 0.004178 | [0.000195, 0.008150] |
| H−(H−A) | Erholung | -0.65 | [-1.71, 0.43] |
| H−(H−N) | Radius | 0.001035 | [-0.002328, 0.004544] |
| H−(H−N) | Schritte | 0.39 | [-2.20, 3.04] |
| H−(H−N) | Todesanteil | 0.0000 | [-0.0650, 0.0650] |
| H−(H−N) | Endbudget | 14.52 | [-130.24, 159.38] |
| H−(H−N) | Regime | 0.002832 | [-0.001246, 0.007009] |
| H−(H−N) | Erholung | 0.10 | [-1.79, 2.13] |
