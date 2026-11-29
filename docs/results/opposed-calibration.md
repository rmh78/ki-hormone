# Gegenläufige Temperaturen

Energie-Regel aus, Gruppe K, Startbudget 5000, Schrittkosten 97, tokens_per_unit 70835, n=5, Obergrenze 160.
Regime 0 bewertet die logistisch um 0.5 gestauchten Mittelpunkte, Breite 0.2.
Regime 1 legt die Mittelpunkte auf ein Raster der Weite 0.28 und bewertet diese Lage.
Der Wechsel folgt dem bisherigen Zeitplan, erster Schritt 40 plus Versatz, danach alle 40.
Das Maß ist der beste bestätigte Held-out-Radius. Das 95-%-Intervall ist gepaart, 10000 Ziehungen, Seed 20261128, Indizes 250 und 9749.
Eine Temperatur gilt als schlechter, wenn das Intervall der Differenz beste minus diese Temperatur strikt über 0 liegt.

## Iterationen

Die folgenden Versuche liefen auf den Probe-Seeds 7000 bis 7047, nicht auf den Seeds dieser Tabelle.

1. Eine Verschiebung der Mittelpunkte ändert die Rangfolge der Temperaturen nicht. Beide Regime bevorzugen weiter etwa 0.2 bis 0.5. Verworfen.
2. Eine reine Potenz in Regime 1, Regime 0 das Quadrat: Regime 1 kann 0.7 oder 1.0 bevorzugen, im Quadrat bleibt die beste Temperatur bei 0.5 und mehrere Temperaturen sind in beiden Regimen nicht getrennt. Verworfen.
3. Logistische Breite 0.2 und Potenz 6, Obergrenze 80: auf 24 Seeds sah Regime 0 eindeutig aus, auf 48 Seeds sind 0.2, 0.5 und 0.7 von 0.3 nicht getrennt. Verworfen.
4. Dieselbe Stauchung, Obergrenze 160, Potenz 5. Auf den Seeds 6000 bis 6159 ist 0.5 in beiden Regimen nicht getrennt. Verworfen.
5. Höhere Potenzen schrumpfen den Radius, ohne 0.5 stabil von 0.7 zu trennen. Verworfen.
6. Regime 1 legt die Punkte auf ein Raster. Weite 0.28 trennt auf den Probe-Seeds 7500 bis 7579 jede Temperatur außer der besten 1.0. Festgelegt und auf frischen Seeds bestätigt.

## Regime 0, Seeds 6000 bis 6079

| Temperatur | Radius | gegen die beste | 95-%-Intervall |
| --- | --- | --- | --- |
| 0.1 | 0.13142 | schlechter | 0.01702 [0.00911, 0.02562] |
| 0.2 | 0.14787 | nicht getrennt | 0.00057 [-0.00479, 0.00562] |
| 0.3 | 0.14844 | beste | |
| 0.5 | 0.14773 | nicht getrennt | 0.00071 [-0.00641, 0.00685] |
| 0.7 | 0.13862 | schlechter | 0.00982 [0.00230, 0.01721] |
| 1.0 | 0.13242 | schlechter | 0.01602 [0.00878, 0.02251] |

## Regime 1, Seeds 6300 bis 6379

| Temperatur | Radius | gegen die beste | 95-%-Intervall |
| --- | --- | --- | --- |
| 0.1 | 0.01575 | schlechter | 0.04450 [0.03025, 0.05900] |
| 0.2 | 0.01925 | schlechter | 0.04100 [0.02700, 0.05550] |
| 0.3 | 0.02650 | schlechter | 0.03375 [0.02025, 0.04775] |
| 0.5 | 0.03875 | schlechter | 0.02150 [0.01000, 0.03375] |
| 0.7 | 0.04750 | schlechter | 0.01275 [0.00100, 0.02475] |
| 1.0 | 0.06025 | beste | |

## Wechsel, Seeds 6600 bis 6679

| Temperatur | Radius | gegen die beste | 95-%-Intervall |
| --- | --- | --- | --- |
| 0.1 | 0.10123 | schlechter | 0.03083 [0.01972, 0.04206] |
| 0.2 | 0.12674 | nicht getrennt | 0.00531 [-0.00331, 0.01382] |
| 0.3 | 0.13206 | beste | |
| 0.5 | 0.12484 | nicht getrennt | 0.00721 [-0.00343, 0.01839] |
| 0.7 | 0.12745 | nicht getrennt | 0.00461 [-0.00701, 0.01660] |
| 1.0 | 0.11115 | schlechter | 0.02091 [0.00810, 0.03430] |

| Temperatur | Erholung |
| --- | --- |
| 0.1 | 31.68 |
| 0.2 | 23.28 |
| 0.3 | 16.30 |
| 0.5 | 15.51 |
| 0.7 | 17.19 |
| 1.0 | 21.78 |

Beste Temperatur in Regime 0: 0.3. Beste Temperatur in Regime 1: 1.0.

Beleg: jede feste Temperatur ist in mindestens einem Regime schlechter.
