# Tasks

## 1. Zustände

- [ ] 1.1 Implementiere den Default-Update aus design.md und prüfe Richtung, die Schrittgrenze 0.05 und die Grenzen `[0, 1]` an festen Gewinn- und Fehlfolgen.
- [ ] 1.2 Prüfe, dass N die räumliche Streuung hebt, S den Neustart hinauszögert und A nur die Schrittweite der Anpassung skaliert.

## 2. Energie-Regel und Kontrollen

- [ ] 2.1 Prüfe Temperatur 0.3 oberhalb von R und 1.0 bei R und darunter, gleichen erwarteten Verbrauch über 50 Schritte und höhere Streuung bei 1.0.
- [ ] 2.2 Prüfe Placebo, die Ablation jedes Hormons und die zustandsfreie Variante am selben Seed: Placebo verändert die Vorschläge nicht, die Ablation klemmt nur das genannte Hormon, die zustandsfreie Variante bleibt bei Temperatur 0.3.
- [ ] 2.3 Zeige die fünf Verläufe und die aktive Kontrolle in der Ansicht und prüfe, dass die gezeichneten Werte aus `hormone_state` kommen.

## Workflow follow-up

- Erst umsetzen, wenn Schritt 4 ausdrücklich geöffnet ist.
