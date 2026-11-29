# hormones Specification

## Purpose

Gibt dem Agenten fünf langsame Zustandsvariablen. Ohne Gruppe werden sie nur berechnet und angezeigt. In den Gruppen H, P und K steuern sie die Politik wie unten festgelegt.

## Requirements

### Requirement: Fünf langsame Zustände
Der Agent MUST die Zustände D, N, S, A und C führen. Jeder MUST im Intervall von 0 bis 1 liegen und bei 0.5 starten, sofern kein geerbter Sollwert etwas anderes sagt. Der ereignisgetriebene Anteil eines Schritts MUST höchstens 0.05 betragen. Der Abbau zum Grundwert kommt davor und zählt nicht zu diesem Deckel. Dieselbe Historie MUST dieselben Verläufe ergeben.

#### Scenario: Startwerte
- **WHEN** ein Hormon-Lauf ohne geerbte Sollwerte beginnt
- **THEN** stehen D, N, S, A und C auf 0.5

#### Scenario: Ein Schritt
- **WHEN** ein Zustand sich vom Startwert 0.5 aus aktualisiert
- **THEN** liegt er weiter zwischen 0 und 1
- **AND** der Abstand zum vorigen Wert ist höchstens 0.05

### Requirement: Dopamin folgt dem Vorhersagefehler
D MUST steigen, wenn der vom Prüfer angenommene Radiuszuwachs über der Vorhersage liegt, und MUST fallen, wenn er darunter liegt. Der Zuwachs MUST der positive Zuwachs dieses Schritts sein, sonst 0. Die Vorhersage MUST bei 0 starten und um 0.2 mal den Fehler nachziehen, nicht unter 0. Die Bewegung von D MUST auf 0.05 begrenzt sein.

#### Scenario: Positive Überraschung
- **WHEN** der angenommene Zuwachs größer ist als die gespeicherte Vorhersage
- **THEN** ist D danach höher als davor

#### Scenario: Enttäuschung
- **WHEN** der angenommene Zuwachs kleiner ist als die gespeicherte Vorhersage
- **THEN** ist D danach niedriger als davor

### Requirement: Serotonin folgt der Absicherung
sat MUST ein EMA mit Gewicht 0.05 über den Indikator einer Held-out-Auswertung sein und bei 0.5 starten. Eine Auswertung MUST den Indikator auf 1 setzen, wenn sie bestätigt, und auf 0, wenn sie nicht bestätigt. Ohne Auswertung MUST sat unverändert bleiben. S MUST sich in jedem Schritt um höchstens 0.01 in Richtung sat bewegen, ohne über sat hinaus. Die Geduld `5 + round(20 * S)` MUST im Ereignis stehen.

#### Scenario: Ohne Absicherung
- **WHEN** ein Schritt keine Held-out-Auswertung hat
- **THEN** bleibt sat unverändert
- **AND** S bewegt sich um höchstens 0.01 auf das bestehende sat zu

#### Scenario: Ohne Auswertung
- **WHEN** ein Schritt keine Held-out-Auswertung hat
- **THEN** bleibt sat unverändert
- **AND** S bewegt sich um höchstens 0.01 auf das bestehende sat zu

#### Scenario: Auswertung ohne Bestätigung
- **WHEN** der Held-out-Satz die Verbesserung nicht bestätigt
- **THEN** sinkt sat
- **AND** S bewegt sich um höchstens 0.01 darauf zu

#### Scenario: Mit Absicherung
- **WHEN** der Held-out-Satz die Verbesserung bestätigt
- **THEN** steigt sat
- **AND** S bewegt sich um höchstens 0.01 darauf zu

#### Scenario: Trockene Schritte zwischen Bestätigungen
- **WHEN** zwei bestätigte Auswertungen durch viele Schritte ohne Auswertung getrennt sind
- **THEN** sinkt S in keinem dieser Schritte

### Requirement: Acetylcholin folgt dem Fehler
A MUST steigen, wenn der Betrag des Vorhersagefehlers strikt über dem Fehler-EMA liegt, und sonst fallen. Das EMA MUST bei 0 starten, Gewicht 0.1 haben und erst nach dem Vergleich nachziehen.

#### Scenario: Große Fehler
- **WHEN** der Betrag des Fehlers über dem bisherigen EMA liegt
- **THEN** ist A danach höher als davor

#### Scenario: Kleine Fehler
- **WHEN** der Betrag des Fehlers nicht über dem bisherigen EMA liegt
- **THEN** ist A danach niedriger als davor

### Requirement: Cortisol folgt Belastung
C MUST um 0.03 steigen, wenn das Budget nach Kosten und Nahrung unter dem Stand am Ende des vorigen Schritts liegt oder der Prüfer keine Verbesserung annimmt. Beide Auslöser MUST zusammen nur ein plus 0.03 ergeben. C MUST um 0.03 fallen, wenn der Held-out-Satz bestätigt. Liegt das Budget strikt unter 40 Prozent des Startbudgets, MUST zusätzlich 0.02 dazukommen. Die Summe MUST auf plus oder minus 0.05 begrenzt sein.

#### Scenario: Zwei Auslöser, ein Anstieg
- **WHEN** das Budget fällt und der Prüfer keine Verbesserung annimmt
- **THEN** steigt C um 0.03 und nicht um 0.06

#### Scenario: Entwarnung
- **WHEN** der Held-out-Satz bestätigt und das Budget nicht fällt und über der Schwelle liegt
- **THEN** fällt C um 0.03

#### Scenario: Unter dem Bedarf
- **WHEN** das Budget nach dem Schritt strikt unter 40 Prozent des Startbudgets liegt
- **THEN** enthält die Änderung von C zusätzlich 0.02

### Requirement: Keine Wirkung auf Vorschläge
Ein Lauf ohne Gruppe MUST die Temperatur, die Streuung, die Neustarts und die vorgeschlagenen Mittelpunkte nicht aus den Hormonwerten ändern. Die Geduld MUST nur geloggt werden.

#### Scenario: Gleicher Vorschlag
- **WHEN** ein Lauf ohne Gruppe Hormone fortschreibt
- **THEN** bleiben Temperatur und vorgeschlagene Mittelpunkte die des Erzeugers
- **AND** die Geduld steht nur im Ereignis

### Requirement: Drei Gruppen
Ein Lauf MUST eine der Gruppen H, P, K, H2 oder P2 tragen können. H und H2 MUST die geloggten Zustände in die Politik lesen. P und P2 MUST die Zustände weiter berechnen und loggen, und die Politik MUST überall 0.5 lesen. K MUST die Temperatur auf 0.3 festsetzen und die Energie-Regel auslassen. Dieselbe Gruppe, derselbe Seed und derselbe Erzeuger MUST dieselben Mittelpunkte ergeben, solange das Budget die Entscheidungen nicht ändert.

#### Scenario: Placebo liest 0.5
- **WHEN** die geloggten Zustände von 0.5 abweichen und die Gruppe P oder P2 ist
- **THEN** entsprechen Streuung, Temperatur und Neustartentscheidung den festen Werten 0.5

#### Scenario: Zustandslos bleibt bei 0.3
- **WHEN** die Gruppe K ist und das Budget auf oder unter 40 Prozent des Startbudgets liegt
- **THEN** bleibt die Temperatur 0.3

### Requirement: Energie-Regel
Für H, P, H2 und P2 MUST die Temperatur-Basis 0.3 sein, wenn das Budget strikt über 40 Prozent des Startbudgets liegt. Auf oder unter dieser Schwelle MUST sie für H und P 1.0 und für H2 und P2 0.6 sein. Die Reservierung MUST davon unabhängig bleiben.

#### Scenario: Über dem Bedarf
- **WHEN** das Budget strikt über 40 Prozent des Startbudgets liegt und die Gruppe H, P, H2 oder P2 ist
- **THEN** ist die Temperatur-Basis 0.3

#### Scenario: Auf oder unter dem Bedarf
- **WHEN** das Budget auf oder unter 40 Prozent des Startbudgets liegt und die Gruppe H oder P ist
- **THEN** ist die Temperatur-Basis 1.0

### Requirement: Lokale Schrittweite
Beim lokalen Erzeuger MUST die Streuung `sigma0 * (0.5 + N) * (0.5 + A) * (T / 0.3)` sein. `sigma0` MUST 0.035 sein. N und A MUST die Politikwerte sein. T MUST die Temperatur-Basis der Energie-Regel sein. Beim Modellerzeuger MUST N die räumliche Streuung nicht ändern.

#### Scenario: Acetylcholin skaliert die Basis
- **WHEN** N auf 0.5 steht, T 0.3 ist und A die Politik bestimmt
- **THEN** ist die Streuung das `(0.5 + A)`-fache von 0.035

### Requirement: Modelltemperatur
Beim Modellerzeuger MUST die Temperatur für H, P, H2 und P2 `T + 0.4 * (N - 0.5)` sein, begrenzt auf 0.1 bis 1.2. N MUST der Politikwert sein. K MUST 0.3 verwenden.

#### Scenario: Noradrenalin hebt nur die Modelltemperatur
- **WHEN** die Gruppe H ist, die Basis 0.3 ist und N über 0.5 liegt
- **THEN** liegt die Modelltemperatur über 0.3
- **AND** höchstens bei 1.2

### Requirement: Neustart nach Geduld
Liegt eine Bestpackung vor und sind seit der letzten angenommenen Verbesserung mindestens `5 + round(20 * S)` Schritte vergangen, MUST der nächste Vorschlag ein Neustart sein. S MUST der Politikwert sein. Der lokale Erzeuger MUST dann eine neue Zufallslage aus dem Zufallsstrom des Laufs vorschlagen. Der Modellerzeuger MUST die bisherige Bestpackung aus dem Prompt nehmen und MUST eine seed-abhängige Zufallslage als frischen Start nennen. Danach MUST der Zähler neu beginnen.

#### Scenario: Frischer Prompt
- **WHEN** der Modellerzeuger die Geduld erreicht hat
- **THEN** enthält der Prompt die bisherige Bestpackung nicht
- **AND** er nennt eine Zufallslage

#### Scenario: Lokaler Neustart
- **WHEN** der lokale Erzeuger die Geduld erreicht hat
- **THEN** ist der Vorschlag keine kleine Verschiebung der Bestpackung

### Requirement: Verbrauchsmittel ohne Reservierungswirkung
μ MUST bei 100 starten. Nach einem Schritt MUST μ der Mittelwert der tatsächlich abgebuchten Tokens der letzten bis zu fünf Schritte sein. Eine zurückgegebene Reservierung MUST als Abbuchung 0 zählen. μ MUST die Reservierung nicht ändern. Die Reservierung MUST die Wörter des jeweiligen Prompts plus 256 bleiben.

#### Scenario: Startwert
- **WHEN** noch kein Schritt abgebucht hat
- **THEN** ist μ 100

#### Scenario: Reservierung folgt dem Prompt
- **WHEN** ein Modellschritt einen Prompt sendet
- **THEN** ist die Reservierung die Wortzahl dieses Prompts plus 256

### Requirement: D und C ohne Hebel
D und C MUST in diesem Schritt Temperatur, Streuung und Neustart nicht ändern. Ablationen einzelner Hormone MUST in diesem Schritt nicht wählbar sein.

#### Scenario: Nur D und C ändern sich
- **WHEN** zwei Politiken von H sich nur in D und C unterscheiden
- **THEN** bleiben Streuung, Temperatur und Geduld gleich

### Requirement: Vergleich der Gruppen
Der Gruppenvergleich MUST H, P, K, H2 und P2 mit dem lokalen Erzeuger auf den Seeds 0 bis 99 ausführen. Alle fünf MUST n=5, dasselbe Startbudget, dieselben Schrittkosten und dasselbe `tokens_per_unit` nutzen.

#### Scenario: Tabelle
- **WHEN** der Vergleich läuft
- **THEN** entsteht die Tabelle der kalibrierten Knappheit für alle fünf Gruppen

### Requirement: Simulierte Schrittkosten
Ein lokaler Schritt mit positiven Schrittkosten MUST diese feste Zahl vor dem Futter abbuchen, wenn das Konto sie deckt. Die Nahrung MUST die bestehende Belohnungsregel bleiben. Schrittkosten 0 MUST das Konto nicht wegen des Schritts senken. Reicht das Konto nicht, MUST der Agent ohne neuen Vorschlag sterben. Ein Zuschlag nach der Streuung MUST nicht entstehen.

#### Scenario: Fixe 97
- **WHEN** ein lokaler Schritt Kosten 97 hat und das Konto sie deckt
- **THEN** sinkt das Konto vor dem Futter um 97

#### Scenario: Futter bleibt
- **WHEN** der Prüfer dabei einen Radiuszuwachs meldet
- **THEN** beträgt der Sofortanteil 75 Prozent der Belohnung

#### Scenario: Verbrauch
- **WHEN** der erste lokale Schritt 97 abbucht
- **THEN** ist μ 97

#### Scenario: Nicht gedeckt
- **WHEN** das Restkonto unter den Schrittkosten liegt
- **THEN** stirbt der Agent
- **AND** es gibt keinen neuen Vorschlag

#### Scenario: Keine Kosten
- **WHEN** die Schrittkosten 0 sind und der Schritt kein Futter bringt
- **THEN** bleibt das Konto stehen

### Requirement: Knappheit im Vergleich
Die Knappheit MUST mit Startbudget 5000, Schrittkosten 97, `tokens_per_unit` 70835 und höchstens 150 Schritten laufen. Trockene Schritte ohne diese Nahrung MUST die Energie-Schwelle erreichen können. Gruppe K MUST dabei auf Temperatur 0.3 bleiben.

#### Scenario: Parameter
- **WHEN** die Knappheit startet
- **THEN** ist das Startbudget 5000, die Schrittkosten sind 97, `tokens_per_unit` ist 70835 und die Obergrenze ist 150

#### Scenario: Schwelle und Tod
- **WHEN** lokale Schritte mit Kosten 97 und ohne Futter bei Budget 5000 weiterlaufen
- **THEN** erreicht H die Energie-Schwelle mit Temperatur 1.0
- **AND** H2 erreicht sie mit Temperatur 0.6
- **AND** K bleibt auf Temperatur 0.3

### Requirement: Kennzahlen der Gruppen
Jede Gruppe MUST Mittelwert und Stichprobenstreuung von genau vier Maßen nennen: bester bestätigter Held-out-Radius, überlebte Schritte, Todesanteil und Endbudget. Der Todesanteil MUST der Mittelwert von 0 und 1 sein. Weitere Maße MUST nicht hinzukommen.

#### Scenario: Vier Maße
- **WHEN** eine Gruppe zusammengefasst wird
- **THEN** liegen genau diese vier Maße als Mittelwert und Streuung vor

### Requirement: Gepaarte Konfidenzintervalle
Für H minus P, P minus K, H2 minus P2 und P2 minus K MUST jedes der vier Maße die mittlere gepaarte Differenz und ein 95-Prozent-Bootstrap-Intervall nennen. Das Bootstrap MUST je Kontrast und Maß 10000 Ziehungen mit Zurücklegen aus `random.Random(20261128)` ziehen. Die Grenzen MUST die sortierten Mittel an Index 250 und 9749 sein.

#### Scenario: Fester Seed
- **WHEN** dieselbe Differenz zweimal ausgewertet wird
- **THEN** sind die Intervalle gleich

#### Scenario: Konstante Differenz
- **WHEN** alle gepaarten Differenzen eines Maßes gleich sind
- **THEN** liegen beide Grenzen auf diesem Wert

### Requirement: Reproduzierbare Tabelle
`python -m ki_hormone.compare` MUST die Tabelle und die Überlebenskurve nach `docs/results/group-comparison.md` und `docs/results/survival.svg` schreiben. Der README MUST diesen Befehl und `python -m ki_hormone.calibrate` nennen.

#### Scenario: Datei
- **WHEN** der Befehl im Repo-Wurzelverzeichnis läuft
- **THEN** enthält die Tabelle die fünf Gruppen und die vier Kontraste
- **AND** die Kurve trägt Achsenbeschriftung und Legende

### Requirement: Kalibrierung der Nahrung
Die Kalibrierung MUST `tokens_per_unit` für Gruppe K auf den Seeds 1000 bis 1099 suchen. Startbudget MUST 5000, Schrittkosten 97, Obergrenze 150 und n=5 sein. Ein Seed MUST als überlebend zählen, wenn der Lauf die Obergrenze erreicht. Gewählt MUST der positive ganzzahlige Wert mit dem kleinsten Abstand zu 50 Überlebenden sein. Bei gleichem Abstand MUST der kleinere Wert gelten. Die Seeds 0 bis 99 MUST in der Suche nicht vorkommen.

#### Scenario: Getrennte Seeds
- **WHEN** die Kalibrierung läuft
- **THEN** verwendet sie die Seeds 1000 bis 1099
- **AND** keinen Seed von 0 bis 99

#### Scenario: Gleicher Abstand
- **WHEN** zwei Werte gleich weit von 50 Überlebenden entfernt sind
- **THEN** gilt der kleinere Wert

### Requirement: Festgeschriebener Nahrungswert
Der Gruppenvergleich MUST `tokens_per_unit` 70835 verwenden. Auf den Kalibrier-Seeds MUST dieser Wert genau 50 von 100 Seeds der Gruppe K überleben lassen.

#### Scenario: Festgeschrieben
- **WHEN** der Gruppenvergleich die Knappheit startet
- **THEN** ist `tokens_per_unit` 70835

### Requirement: Milde Knappheit
H2 MUST dieselben Politikwerte lesen wie H. P2 MUST dieselben festen Werte 0.5 lesen wie P. Auf oder unter 40 Prozent des Startbudgets MUST die Temperatur-Basis von H2 und P2 0.6 sein.

#### Scenario: H2 unter der Schwelle
- **WHEN** das Budget von H2 auf oder unter 40 Prozent des Startbudgets liegt
- **THEN** ist die Temperatur-Basis 0.6

#### Scenario: P2 liest 0.5
- **WHEN** die geloggten Zustände von 0.5 abweichen und die Gruppe P2 ist
- **THEN** liest die Politik überall 0.5
- **AND** die Temperatur-Basis auf oder unter der Schwelle ist 0.6

### Requirement: Überlebenskurve
Die Kurve MUST für jede der fünf Gruppen und für jeden Schritt von 0 bis zur Obergrenze den Anteil der Seeds zeigen, deren abgeschlossene Schritte mindestens dieser Schritt sind. Sie MUST die Achsen beschriften und eine Legende der fünf Gruppen tragen.

#### Scenario: Schritt der noch lebt
- **WHEN** ein Seed 62 Schritte abgeschlossen hat und danach stirbt
- **THEN** zählt er beim Anteil von Schritt 62
- **AND** nicht mehr beim Anteil von Schritt 63

### Requirement: Replikation auf frischen Seeds
Die Replikation MUST H, P und K mit dem lokalen Erzeuger auf den Seeds 2000 bis 2199 ausführen. Startbudget MUST 5000, Schrittkosten 97, `tokens_per_unit` 70835, n=5 und die Obergrenze 150 sein. Der Kontrast H minus P MUST für die vier bisherigen Maße das bisherige Bootstrap nutzen.

#### Scenario: Frische Seeds
- **WHEN** die Replikation läuft
- **THEN** sind die Seeds 2000 bis 2199
- **AND** kein Seed aus 0 bis 99 oder aus 1000 bis 1099 kommt vor

#### Scenario: H gegen P
- **WHEN** der Kontrast H minus P berechnet wird
- **THEN** hat jedes der vier Maße eine mittlere gepaarte Differenz und ein 95-Prozent-Intervall

### Requirement: Ablation eines Politikwerts
H−N MUST wie H lesen und N in der Politik auf 0.5 festsetzen. H−A MUST A auf 0.5 festsetzen. H−S MUST S auf 0.5 festsetzen. Die geloggten Zustände MUST sich weiter bewegen. Die Energie-Regel MUST die von H bleiben. D und C MUST keinen neuen Hebel bekommen. Die Kontraste MUST H minus H−N, H minus H−A und H minus H−S sein, auf denselben Seeds und mit demselben Bootstrap.

#### Scenario: N bleibt im Log
- **WHEN** die Gruppe H−N ist und das geloggte N von 0.5 abweicht
- **THEN** liest die Politik N als 0.5

#### Scenario: A fest
- **WHEN** die Gruppe H−A ist
- **THEN** liest die Politik A als 0.5
- **AND** N und S aus dem Log

#### Scenario: S fest
- **WHEN** die Gruppe H−S ist
- **THEN** ist die Geduld der Politik 15

### Requirement: Neustarts und Streuung je Gruppe
Jede Gruppe dieser Replikation MUST die mittlere Anzahl der Geduld-Neustarts je Seed und die mittlere Streuung nennen, jeweils mit Stichprobenstreuung. Ein Neustart MUST ein Schritt mit `restart` wahr sein. Die Streuung eines Seeds MUST der Mittelwert seiner geloggten `sigma`-Werte sein. Diese beiden Angaben MUST keinen eigenen Kontrast bekommen.

#### Scenario: Zwei Neustarts
- **WHEN** ein Seed zwei Schritte mit `restart` wahr hat
- **THEN** zählt die Neustartzahl dieses Seeds 2

### Requirement: Replikationskurve
Die Kurve MUST H, P, K, H−N, H−A und H−S zeigen und MUST die Achsen beschriften und eine Legende tragen. `python -m ki_hormone.replicate` MUST die Tabelle nach `docs/results/replication.md` und die Kurve nach `docs/results/survival-replication.svg` schreiben. Der README MUST den Befehl nennen.

#### Scenario: Datei
- **WHEN** der Befehl im Repo-Wurzelverzeichnis läuft
- **THEN** enthält die Tabelle die sechs Gruppen, die zwei Mechanismusspalten und die vier Kontraste
- **AND** die Kurve nennt die sechs Gruppen

### Requirement: Zwei Regime
Ein Lauf mit Regimen im Modus Streckung MUST in Regime 0 den Radius im Einheitsquadrat messen. Regime 1 MUST denselben Prüfer auf die mit Faktor 2 um (0.5, 0.5) gestreckten Mittelpunkte anwenden. Die beste Lage jedes Regimes MUST im anderen Regime höchstens 70 Prozent ihres Radius behalten. Der Erzeuger MUST das Regime nicht genannt bekommen. Dieser Modus MUST die Voreinstellung bleiben.

#### Scenario: Quadrat-Optimum
- **WHEN** die beste Fünferpackung des Quadrats in Regime 1 bewertet wird
- **THEN** ist ihr Radius höchstens 70 Prozent des Regime-0-Werts

#### Scenario: Gestrecktes Optimum
- **WHEN** die beste Lage von Regime 1 in Regime 0 bewertet wird
- **THEN** ist ihr Radius höchstens 70 Prozent des Regime-1-Werts

### Requirement: Versteckter Zeitplan
Der erste Wechsel MUST bei Schritt 40 plus einem Versatz von −10 bis 10 liegen, danach MUST alle 40 Schritte ein Wechsel folgen, solange der Schritt in der Obergrenze liegt. Der Versatz MUST aus `Random(seed + 50003)` kommen und MUST den Zufallsstrom des Laufs nicht verbrauchen. Vor dem ersten Wechsel MUST Regime 0 gelten. Der Prompt MUST den Wechsel nicht nennen.

#### Scenario: Frühester Wechsel
- **WHEN** die Obergrenze unter 30 liegt
- **THEN** gibt es keinen Wechsel

#### Scenario: Kein Hinweis
- **WHEN** der Prompt den aktuellen Bestwert nennt
- **THEN** enthält er weder das Wort Regime noch das Wort Wechsel

### Requirement: Neubewertung
Beim Wechsel MUST der Bestwert der bisherigen Mittelpunkte im neuen Regime neu gesetzt werden. Die bestätigte Nahrungsmarke derselben Mittelpunkte MUST ebenfalls neu gesetzt werden. Held-out-Radien und Kandidatenradius MUST im aktuellen Regime gemessen werden.

#### Scenario: Bestwert fällt
- **WHEN** ein Wechsel eine vorhandene Bestlage trifft
- **THEN** trägt `regime_changed` den alten und den neuen Radius

### Requirement: Maße der wechselnden Welt
Der Vergleich MUST H, P, K, H−N und H−A auf den Seeds 3000 bis 3199 ausführen. Budget MUST 5000, Kosten 97, n=5 und die Obergrenze 200 sein. Die Nahrung MUST der kalibrierte Wert dieser Welt sein. Zu den vier bisherigen Maßen MUST der mittlere Regime-Score und die Erholungszeit kommen. Kontraste MUST H−P, H−K, P−K, H−(H−A) und H−(H−N) sein, mit dem bisherigen Bootstrap. D und C MUST keinen neuen Hebel bekommen.

#### Scenario: Frische Seeds
- **WHEN** der Vergleich läuft
- **THEN** sind die Seeds 3000 bis 3199
- **AND** kein Seed aus 0 bis 99, 1000 bis 1099 oder 2000 bis 2199 kommt vor

### Requirement: Erholung und Regime-Score
Der Regime-Score MUST der Mittelwert des Bestwerts am Ende jedes ausgeführten Schritts sein. Die Erholung eines Wechsels mit positivem Vorwert MUST die Schritte bis 80 Prozent dieses Vorwerts zählen, höchstens bis zum nächsten Wechsel oder bis zur Obergrenze. Ein Seed ohne solchen Wechsel MUST die Obergrenze als Erholung bekommen.

#### Scenario: Drei Schritte
- **WHEN** das Ziel am Ende des zweiten Schritts nach dem Wechsel erreicht ist
- **THEN** ist die Erholung 3, wenn der Wechselschritt der erste Schritt ist

### Requirement: Verlauf von N und A
Für Gruppe H MUST der mittlere Verlauf von N und A von 10 Schritten vor einem Wechsel bis 30 Schritte danach als Grafik entstehen. Die Grafik MUST die Achsen beschriften und N und A in der Legende nennen. `python -m ki_hormone.shifting` MUST die Tabelle nach `docs/results/regime-comparison.md` und die Grafik nach `docs/results/regime-hormones.svg` schreiben.

#### Scenario: Beschriftung
- **WHEN** die Grafik geschrieben wird
- **THEN** nennt sie die relative Schrittachse, die Zustandsachse, N und A

### Requirement: Kalibrierung der wechselnden Welt
Die Suche MUST `tokens_per_unit` für Gruppe K auf den Seeds 1000 bis 1099 so wählen, dass etwa 50 von 100 die Obergrenze 200 erreichen. Budget MUST 5000 und die Kosten 97 sein. Die Regel MUST dieselbe sein wie bei der bisherigen Kalibrierung: kleinster Abstand zu 50, bei Gleichstand der kleinere Wert. Das Ergebnis MUST in `docs/results/regime-calibration.md` stehen.

#### Scenario: Hälfte
- **WHEN** die Suche endet
- **THEN** ist der gewählte Wert der mit dem kleinsten Abstand zu 50 Überlebenden

### Requirement: Festgeschriebene Nahrung
Der Vergleich MUST `tokens_per_unit` 110042 nutzen. Auf den Seeds 1000 bis 1099 MUST dieser Wert 50 von 100 Läufen der Gruppe K über die Obergrenze 200 bringen.

#### Scenario: Wiederholte Suche
- **WHEN** die Suche auf diesen Seeds wiederholt wird
- **THEN** ist der gewählte Wert 110042
- **AND** 50 Seeds überleben

### Requirement: Abbau zum Grundwert
D, N, S, A und C MUST sich in jedem Schritt vor den Ereignissen zum Grundwert 0.5 abbauen. Die Verschiebung MUST `(0.5 - x) * (1 - 2^(-1/h))` sein. Die Halbwertszeit h MUST Konfiguration sein, mit den Werten N 8, A 8, D 10, C 20 und S 30. Ohne Ereignisse MUST jeder Zustand von 0 und von 1 aus wieder bei 0.5 ankommen.

#### Scenario: Ohne Ereignisse
- **WHEN** ein Zustand bei 0 oder bei 1 startet und nur der Abbau läuft
- **THEN** liegt er nach vielen Schritten wieder bei 0.5

#### Scenario: Halbwertszeit
- **WHEN** N bei 1 startet und acht Schritte nur der Abbau läuft
- **THEN** liegt N bei 0.75

### Requirement: Noradrenalin folgt der Überraschung
N MUST sich um `0.03 * clip(z - 1, -1, 1)` verschieben. z MUST `|delta| / EMA` sein. Das EMA MUST das Fehler-EMA mit Gewicht 0.1 sein und MUST vor dem Nachziehen gelesen werden. Ist das EMA 0 und der Fehler 0, MUST die Verschiebung 0 sein. Ist das EMA 0 und der Fehler positiv, MUST die Verschiebung +0.03 sein. Ein Schritt ohne Fortschritt MUST N nicht mehr allein deshalb heben.

#### Scenario: Lange Durststrecke
- **WHEN** zwanzig Schritte den Fehler 0 haben und das EMA bei 0 startet
- **THEN** bleibt N auf 0.5

#### Scenario: Erster großer Fehler
- **WHEN** der Betrag des Fehlers positiv ist und das EMA noch 0 ist
- **THEN** steigt N um 0.03

### Requirement: Verlauf ohne Kleben
Ein lokaler Lauf der Gruppe H MUST die Verläufe von D, N, S, A und C zeichnen, mit Legende und beschrifteten Achsen. D, N, S und A MUST in diesem Lauf nicht über viele Schritte innerhalb von 0.02 an 0 oder an 1 liegen. C MAY am Wert 1 liegen, solange das Budget in fast jedem Schritt fällt.

#### Scenario: Gezeichneter Lauf
- **WHEN** der festgelegte lokale Lauf ausgewertet wird
- **THEN** liegen D, N, S und A nie 24 Schritte lang am Rand
- **AND** die Grafik nennt D, N, S, A, C, den Schritt und den Zustand

### Requirement: Abschaltbare Energie-Regel
Die Energie-Regel MUST abschaltbar sein. Ist sie aus, MUST die Temperatur-Basis auch auf oder unter 40 Prozent des Startbudgets die gesetzte feste Temperatur bleiben, oder 0.3, wenn keine feste Temperatur gesetzt ist. Die Voreinstellung MUST die bisherige Regel sein.

#### Scenario: Aus unter der Schwelle
- **WHEN** die Energie-Regel aus ist, die feste Temperatur 0.2 ist und das Budget unter der Schwelle liegt
- **THEN** bleibt die Temperatur-Basis 0.2

### Requirement: Gegenläufige Regime
Im Modus opposed MUST Regime 0 die Mittelpunkte logistisch um 0.5 mit Breite 0.2 stauchen. Regime 1 MUST sie auf ein Raster der Weite 0.28 legen und diese Lage bewerten. Die Kalibrierung MUST die Energie-Regel auslassen. Jede Temperatur aus 0.1, 0.2, 0.3, 0.5, 0.7 und 1.0 MUST in mindestens einem Einzelregime schlechter sein als die beste dort. Schlechter MUST heißen, dass das gepaarte 95-%-Intervall die 0 nicht enthält. Die Seeds MUST außerhalb der Blöcke 4000 und 5000 liegen.

#### Scenario: Raster
- **WHEN** ein Wert auf das Raster 0.28 gelegt wird
- **THEN** liegt er auf einem Vielfachen von 0.28 oder auf dem Rand des Quadrats

#### Scenario: Beleg
- **WHEN** die festgeschriebene Kalibrierung gelesen wird
- **THEN** ist jede der sechs Temperaturen in mindestens einem Regime schlechter als die beste dort

### Requirement: Gegner ohne Hormone
Der Vergleich MUST die Gruppen H, P, die festen Temperaturen 0.1, 0.2, 0.3, 0.5, 0.7 und 1.0, A1, A2, H−N, H−A und H−S enthalten. A1 MUST bei Erfolg die Temperatur mit 1.5 multiplizieren und sonst mit 1.5 hoch −1/4, innerhalb von 0.1 bis 1.2, Start 0.5. A2 MUST UCB1 auf 0.2, 0.5 und 0.9 sein. Die Belohnung MUST der angenommene Radiuszuwachs sein, sonst 0. Jeder Arm MUST einmal zuerst gezogen werden. Die Energie-Regel MUST aus sein. H und die Ablationen MUST die Basis 0.45 nutzen.

#### Scenario: Erster Zug
- **WHEN** A2 noch keinen Arm bewertet hat
- **THEN** zieht es die Arme 0.2, 0.5 und 0.9 in dieser Reihenfolge

### Requirement: Vorab-Kriterium
Das Kriterium MUST vor dem ersten Lauf auf den Seeds 4000 bis 4199 stehen und MUST danach unverändert bleiben. Gestützt gilt nur, wenn H in beiden Blöcken beide Gegner in mindestens drei der sechs Maße schlägt. Ein Schlag MUST ein gepaartes 95-%-Intervall auf der günstigen Seite sein, das 0 nicht enthält. Sonst MUST das Ergebnis nicht gestützt heißen.

#### Scenario: Urteil
- **WHEN** die Vergleichstabelle geschrieben wird
- **THEN** heißt das Urteil gestützt oder nicht gestützt
