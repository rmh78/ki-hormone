# Replikation und Ablationen

Seeds 2000 bis 2199. Startbudget 5000, Schrittkosten 97, tokens_per_unit 70835, Obergrenze 150, n=5. H−N liest N als 0.5, H−A liest A als 0.5, H−S liest S als 0.5. Sonst lesen sie wie H. D und C bekommen keinen Hebel. Die Maße sind bester bestätigter Held-out-Radius, überlebte Schritte, Todesanteil und Endbudget. Dazu je Gruppe die mittlere Anzahl der Geduld-Neustarts und die mittlere Streuung. Die Streuung ist die Stichprobenstreuung. Kontraste sind H minus P, H minus H−N, H minus H−A und H minus H−S. Das 95-%-Intervall kommt aus 10000 Bootstrap-Ziehungen mit Seed 20261128, Grenzen an den sortierten Indizes 250 und 9749. Die Überlebenskurve steht in `survival-replication.svg`. Weitere Maße und Kontraste sind nicht enthalten.

| Gruppe | Radius | Schritte | Todesanteil | Endbudget | Neustarts | Streuung |
| --- | --- | --- | --- | --- | --- | --- |
| H | 0.142779 ± 0.025457 | 141.75 ± 13.56 | 0.4300 ± 0.4963 | 744.72 ± 870.90 | 3.57 ± 1.28 | 0.03650 ± 0.00451 |
| P | 0.139707 ± 0.024690 | 140.97 ± 13.81 | 0.4800 ± 0.5009 | 605.47 ± 764.64 | 5.15 ± 1.35 | 0.04368 ± 0.00493 |
| K | 0.142405 ± 0.023380 | 142.41 ± 12.68 | 0.4200 ± 0.4948 | 656.57 ± 772.37 | 5.00 ± 1.42 | 0.03500 ± 0.00000 |
| H−N | 0.141577 ± 0.024752 | 141.21 ± 13.38 | 0.4400 ± 0.4976 | 713.29 ± 804.32 | 3.10 ± 1.27 | 0.02624 ± 0.00339 |
| H−A | 0.136578 ± 0.023359 | 140.34 ± 14.14 | 0.5650 ± 0.4970 | 442.25 ± 619.80 | 4.72 ± 1.26 | 0.06416 ± 0.00605 |
| H−S | 0.142642 ± 0.025400 | 141.68 ± 13.61 | 0.4350 ± 0.4970 | 742.24 ± 864.97 | 4.64 ± 1.34 | 0.03649 ± 0.00452 |

| Kontrast | Maß | Mittlere gepaarte Differenz | 95-%-Intervall |
| --- | --- | --- | --- |
| H−P | Radius | 0.003072 | [0.000145, 0.005966] |
| H−P | Schritte | 0.77 | [-0.93, 2.43] |
| H−P | Todesanteil | -0.0500 | [-0.1200, 0.0150] |
| H−P | Endbudget | 139.25 | [42.61, 237.40] |
| H−(H−N) | Radius | 0.001202 | [-0.001419, 0.003854] |
| H−(H−N) | Schritte | 0.54 | [-0.93, 2.00] |
| H−(H−N) | Todesanteil | -0.0100 | [-0.0700, 0.0500] |
| H−(H−N) | Endbudget | 31.42 | [-59.87, 124.28] |
| H−(H−A) | Radius | 0.006201 | [0.003418, 0.008936] |
| H−(H−A) | Schritte | 1.40 | [-0.12, 2.94] |
| H−(H−A) | Todesanteil | -0.1350 | [-0.2100, -0.0600] |
| H−(H−A) | Endbudget | 302.46 | [199.41, 408.15] |
| H−(H−S) | Radius | 0.000137 | [-0.001058, 0.001351] |
| H−(H−S) | Schritte | 0.07 | [-0.56, 0.75] |
| H−(H−S) | Todesanteil | -0.0050 | [-0.0350, 0.0250] |
| H−(H−S) | Endbudget | 2.48 | [-35.93, 39.23] |
