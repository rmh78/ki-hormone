# Entscheidender Vergleich

Das Vorab-Kriterium steht in `criterion.md` und ist danach nicht geändert worden. Energie-Regel aus, Modus opposed, Obergrenze 200, n=5, Startbudget 5000, Kosten 97, tokens_per_unit 70835. H und die Ablationen nutzen die Basis 0.45. P nutzt 0.3.

## Test, Seeds 4000 bis 4199

Beste feste Temperatur nach dem Regime-Score: 0.5. Beste adaptive Regel: A2.

| Gruppe | Radius | Schritte | Todesanteil | Endbudget | Regime | Erholung |
| --- | --- | --- | --- | --- | --- | --- |
| H | 0.143124 | 165.95 | 0.5600 | 3757.55 | 0.111780 | 14.92 |
| P | 0.140611 | 167.29 | 0.5300 | 4247.65 | 0.111664 | 12.76 |
| 0.1 | 0.122327 | 146.51 | 0.7050 | 1838.27 | 0.086772 | 28.75 |
| 0.2 | 0.138577 | 160.75 | 0.6000 | 2894.47 | 0.103931 | 18.48 |
| 0.3 | 0.140611 | 167.29 | 0.5300 | 4247.65 | 0.111664 | 12.76 |
| 0.5 | 0.141016 | 169.66 | 0.4800 | 4923.52 | 0.114492 | 12.19 |
| 0.7 | 0.137375 | 174.49 | 0.3650 | 5981.25 | 0.111020 | 12.65 |
| 1.0 | 0.123611 | 161.85 | 0.5000 | 4560.47 | 0.099919 | 19.68 |
| A1 | 0.138423 | 157.09 | 0.6700 | 2530.09 | 0.103178 | 20.33 |
| A2 | 0.142561 | 169.82 | 0.4950 | 4312.19 | 0.112378 | 12.65 |
| H−N | 0.142585 | 165.64 | 0.5800 | 3213.02 | 0.114628 | 11.51 |
| H−A | 0.143261 | 165.19 | 0.5750 | 3312.34 | 0.116008 | 10.85 |
| H−S | 0.143914 | 166.96 | 0.5400 | 3890.09 | 0.113488 | 13.38 |

| Kontrast | Maß | Differenz | 95-%-Intervall | Schlag |
| --- | --- | --- | --- | --- |
| H−0.5 | Radius | 0.002108 | [-0.002185, 0.006476] | nein |
| H−0.5 | Schritte | -3.71 | [-9.98, 2.53] | nein |
| H−0.5 | Todesanteil | 0.0800 | [-0.0100, 0.1700] | nein |
| H−0.5 | Endbudget | -1165.96 | [-2217.30, -68.00] | nein |
| H−0.5 | Regime | -0.002711 | [-0.006512, 0.001195] | nein |
| H−0.5 | Erholung | 2.73 | [-0.31, 5.86] | nein |
| H−A2 | Radius | 0.000564 | [-0.003921, 0.005173] | nein |
| H−A2 | Schritte | -3.88 | [-10.03, 2.27] | nein |
| H−A2 | Todesanteil | 0.0650 | [-0.0250, 0.1550] | nein |
| H−A2 | Endbudget | -554.63 | [-1556.96, 441.27] | nein |
| H−A2 | Regime | -0.000597 | [-0.004719, 0.003563] | nein |
| H−A2 | Erholung | 2.27 | [-0.91, 5.57] | nein |
| H−(H−N) | Radius | 0.000539 | [-0.003169, 0.004546] | nein |
| H−(H−N) | Schritte | 0.31 | [-5.09, 5.84] | nein |
| H−(H−N) | Todesanteil | -0.0200 | [-0.1000, 0.0600] | nein |
| H−(H−N) | Endbudget | 544.53 | [-317.69, 1440.57] | nein |
| H−(H−N) | Regime | -0.002848 | [-0.006301, 0.000628] | nein |
| H−(H−N) | Erholung | 3.41 | [0.69, 6.16] | nein |
| H−(H−A) | Radius | -0.000136 | [-0.004392, 0.004355] | nein |
| H−(H−A) | Schritte | 0.77 | [-4.95, 6.55] | nein |
| H−(H−A) | Todesanteil | -0.0150 | [-0.1000, 0.0700] | nein |
| H−(H−A) | Endbudget | 445.21 | [-444.08, 1368.65] | nein |
| H−(H−A) | Regime | -0.004228 | [-0.007696, -0.000721] | nein |
| H−(H−A) | Erholung | 4.07 | [1.31, 6.87] | nein |
| H−(H−S) | Radius | -0.000790 | [-0.004753, 0.003272] | nein |
| H−(H−S) | Schritte | -1.01 | [-4.89, 2.99] | nein |
| H−(H−S) | Todesanteil | 0.0200 | [-0.0350, 0.0750] | nein |
| H−(H−S) | Endbudget | -132.54 | [-684.55, 430.15] | nein |
| H−(H−S) | Regime | -0.001708 | [-0.004415, 0.001072] | nein |
| H−(H−S) | Erholung | 1.53 | [-0.57, 3.70] | nein |

Schläge gegen die beste feste Temperatur: 0 von 6. Schläge gegen die beste adaptive Regel: 0 von 6.

## Replikation, Seeds 5000 bis 5199

Beste feste Temperatur nach dem Regime-Score: 0.5. Beste adaptive Regel: A2.

| Gruppe | Radius | Schritte | Todesanteil | Endbudget | Regime | Erholung |
| --- | --- | --- | --- | --- | --- | --- |
| H | 0.140113 | 165.10 | 0.5450 | 3487.03 | 0.108750 | 15.16 |
| P | 0.137329 | 164.78 | 0.5350 | 4130.77 | 0.108633 | 13.91 |
| 0.1 | 0.115415 | 143.77 | 0.7200 | 2006.04 | 0.081753 | 31.79 |
| 0.2 | 0.133750 | 157.33 | 0.6200 | 2930.95 | 0.098795 | 21.88 |
| 0.3 | 0.137329 | 164.78 | 0.5350 | 4130.77 | 0.108633 | 13.91 |
| 0.5 | 0.135878 | 166.37 | 0.5050 | 3884.82 | 0.110065 | 12.15 |
| 0.7 | 0.127540 | 161.64 | 0.5300 | 3795.69 | 0.105504 | 14.74 |
| 1.0 | 0.119659 | 159.78 | 0.5200 | 4332.08 | 0.096397 | 20.25 |
| A1 | 0.137075 | 158.25 | 0.6300 | 2468.30 | 0.101301 | 20.75 |
| A2 | 0.136327 | 164.16 | 0.5250 | 4410.90 | 0.106219 | 15.80 |
| H−N | 0.137867 | 164.90 | 0.5300 | 3503.83 | 0.109539 | 13.52 |
| H−A | 0.139605 | 164.13 | 0.5500 | 3473.82 | 0.109375 | 14.07 |
| H−S | 0.138749 | 162.28 | 0.5850 | 3258.36 | 0.108103 | 17.00 |

| Kontrast | Maß | Differenz | 95-%-Intervall | Schlag |
| --- | --- | --- | --- | --- |
| H−0.5 | Radius | 0.004234 | [-0.001052, 0.009438] | nein |
| H−0.5 | Schritte | -1.26 | [-7.12, 4.49] | nein |
| H−0.5 | Todesanteil | 0.0400 | [-0.0400, 0.1200] | nein |
| H−0.5 | Endbudget | -397.79 | [-1321.02, 507.95] | nein |
| H−0.5 | Regime | -0.001315 | [-0.005068, 0.002475] | nein |
| H−0.5 | Erholung | 3.01 | [0.56, 5.53] | nein |
| H−A2 | Radius | 0.003786 | [-0.002016, 0.009444] | nein |
| H−A2 | Schritte | 0.94 | [-5.73, 7.62] | nein |
| H−A2 | Todesanteil | 0.0200 | [-0.0750, 0.1150] | nein |
| H−A2 | Endbudget | -923.88 | [-2017.47, 130.75] | nein |
| H−A2 | Regime | 0.002530 | [-0.002104, 0.007128] | nein |
| H−A2 | Erholung | -0.64 | [-4.07, 2.81] | nein |
| H−(H−N) | Radius | 0.002246 | [-0.001715, 0.006330] | nein |
| H−(H−N) | Schritte | 0.20 | [-5.06, 5.34] | nein |
| H−(H−N) | Todesanteil | 0.0150 | [-0.0650, 0.0950] | nein |
| H−(H−N) | Endbudget | -16.80 | [-835.09, 807.07] | nein |
| H−(H−N) | Regime | -0.000789 | [-0.003435, 0.001950] | nein |
| H−(H−N) | Erholung | 1.64 | [-1.15, 4.23] | nein |
| H−(H−A) | Radius | 0.000507 | [-0.002864, 0.003999] | nein |
| H−(H−A) | Schritte | 0.96 | [-4.09, 6.00] | nein |
| H−(H−A) | Todesanteil | -0.0050 | [-0.0800, 0.0700] | nein |
| H−(H−A) | Endbudget | 13.21 | [-856.88, 870.03] | nein |
| H−(H−A) | Regime | -0.000626 | [-0.003181, 0.001988] | nein |
| H−(H−A) | Erholung | 1.09 | [-1.16, 3.36] | nein |
| H−(H−S) | Radius | 0.001364 | [-0.002163, 0.005107] | nein |
| H−(H−S) | Schritte | 2.83 | [-0.66, 6.32] | nein |
| H−(H−S) | Todesanteil | -0.0400 | [-0.0850, 0.0000] | nein |
| H−(H−S) | Endbudget | 228.67 | [-302.74, 750.45] | nein |
| H−(H−S) | Regime | 0.000646 | [-0.001838, 0.003263] | nein |
| H−(H−S) | Erholung | -1.84 | [-4.37, 0.39] | nein |

Schläge gegen die beste feste Temperatur: 0 von 6. Schläge gegen die beste adaptive Regel: 0 von 6.

Urteil: nicht gestützt.
