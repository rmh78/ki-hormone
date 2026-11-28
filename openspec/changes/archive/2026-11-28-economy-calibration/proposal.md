# Proposal

## Why

Bei Startbudget 5000 und 97 Tokens pro Schritt sterben alle Seeds um Schritt 62. Das Verhalten ändert die Lebensdauer nicht. Die Temperatur 1.0 unter der Schwelle hat P gegenüber K verschlechtert.

## What Changes

- Ein Kalibrier-Skript sucht `tokens_per_unit` auf den Seeds 1000 bis 1099, nur für Gruppe K, so dass etwa 50 von 100 Seeds überleben. Der Wert 70835 wird festgeschrieben.
- H und P behalten unter der Schwelle die Temperatur 1.0. H2 und P2 nutzen dort 0.6. K bleibt auf 0.3.
- Der Vergleich auf den Seeds 0 bis 99 nennt dieselben vier Maße und Bootstrap-Intervalle für H−P, P−K, H2−P2 und P2−K, plus eine Überlebenskurve.

## Capabilities

### New Capabilities

### Modified Capabilities

- `hormones`: Kalibrierte Nahrung, milde Knappheit und die fünf Gruppen im Vergleich.

## Impact

- Die Voreinstellung 10000 für andere Läufe bleibt. Die Ansicht bietet weiter H, P und K.
- D und C bleiben ohne Kopplung an Temperatur, Streuung und Neustart.

## Done When

70835 ist der festgeschriebene Wert, H2 und P2 gehen unter der Schwelle auf 0.6, und Tabelle wie Kurve entstehen aus dem Vergleichsbefehl.
