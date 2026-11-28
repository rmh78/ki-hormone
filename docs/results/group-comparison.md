# Gruppenvergleich

Lokaler Erzeuger, dieselben Seeds in H, P, K, H2 und P2. Die Maße sind bester bestätigter Held-out-Radius, überlebte Schritte, Todesanteil und Endbudget. Die Streuung ist die Stichprobenstreuung. Die gepaarten Differenzen sind H minus P, P minus K, H2 minus P2 und P2 minus K. Das 95-%-Intervall kommt aus 10000 Bootstrap-Ziehungen mit Seed 20261128, Grenzen an den sortierten Indizes 250 und 9749. Die Überlebenskurve steht in `survival.svg`. Weitere Maße sind nicht enthalten.

## Knappheit

Startbudget 5000, Schrittkosten 97, tokens_per_unit 70835, Obergrenze 150, n=5, Seeds 0 bis 99.

| Gruppe | Radius | Schritte | Todesanteil | Endbudget |
| --- | --- | --- | --- | --- |
| H | 0.144203 ± 0.022207 | 143.25 ± 12.21 | 0.4300 ± 0.4976 | 700.93 ± 750.86 |
| P | 0.136744 ± 0.028225 | 139.33 ± 15.58 | 0.5400 ± 0.5009 | 587.68 ± 753.84 |
| K | 0.138778 ± 0.027159 | 140.46 ± 14.71 | 0.5100 ± 0.5024 | 621.78 ± 746.14 |
| H2 | 0.144420 ± 0.022363 | 143.30 ± 12.28 | 0.4200 ± 0.4960 | 711.39 ± 752.04 |
| P2 | 0.139199 ± 0.024030 | 140.45 ± 13.84 | 0.5100 ± 0.5024 | 615.52 ± 757.40 |

| Kontrast | Maß | Mittlere gepaarte Differenz | 95-%-Intervall |
| --- | --- | --- | --- |
| H−P | Radius | 0.007459 | [0.003199, 0.012240] |
| H−P | Schritte | 3.92 | [1.66, 6.48] |
| H−P | Todesanteil | -0.1100 | [-0.2100, -0.0200] |
| H−P | Endbudget | 113.25 | [3.72, 227.70] |
| P−K | Radius | -0.002033 | [-0.003237, -0.001017] |
| P−K | Schritte | -1.13 | [-1.95, -0.46] |
| P−K | Todesanteil | 0.0300 | [0.0000, 0.0700] |
| P−K | Endbudget | -34.10 | [-59.65, -13.16] |
| H2−P2 | Radius | 0.005220 | [0.001832, 0.008915] |
| H2−P2 | Schritte | 2.85 | [1.03, 4.94] |
| H2−P2 | Todesanteil | -0.0900 | [-0.1900, 0.0000] |
| H2−P2 | Endbudget | 95.87 | [-14.87, 208.86] |
| P2−K | Radius | 0.000422 | [-0.002026, 0.003718] |
| P2−K | Schritte | -0.01 | [-1.34, 1.71] |
| P2−K | Todesanteil | 0.0000 | [-0.0300, 0.0300] |
| P2−K | Endbudget | -6.26 | [-37.01, 30.65] |
