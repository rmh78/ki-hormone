# Design

## Context

Siehe proposal.md. Die Hierarchie und die Zahlen 5 Prozent, 20 Prozent und 5 Prozent Migration sind der Vertrag. Die Nischen und die Familienregel sind umkehrbare Defaults. Nicht umsetzen, bevor Schritt 5 geöffnet ist.

## Goals / Non-Goals

**Goals:**

- Vielfalt im Archiv, Auswahl nur über den Prüfer.
- Vererbung des Archivs, Tod des Innenzustands.
- Eine nachrechenbare Zwei-Stamm-Regel.

**Non-Goals:**

- Drei oder mehr Stämme.
- Ein menschliches Ranking.

## Decisions

- Eine Zelle ist `(n, bin_x, bin_y)`. `bin_x` und `bin_y` teilen den Schwerpunkt der Mittelpunkte auf `[0, 1]` in 8 Klassen: `min(7, floor(coord * 8))`. Ein Elite wird nur ersetzt, wenn der Prüfer einen gültigen Radius meldet, der den bisherigen um mehr als `1e-9` übersteigt.
- Beim Tod kopiert der Nachkomme das Archiv. Hormone, Budget, Vorhersage und offene Kredite starten neu. Die Sollwerte sind die fünf Startwerte der Hormone und der Risikoanteil, voreingestellt 0.5 und 0.40. Jeder Sollwert wird mit `(1 + ε)` multipliziert, `ε` normalverteilt mit Mittel 0 und Standardabweichung 0.05. Startwerte der Hormone werden auf `[0, 1]` begrenzt, der Risikoanteil auf `[0.05, 0.95]`.
- Ein Agent gehört zu genau einer Familie, eine Familie zu genau einem Stamm. Nachkommen bleiben in der Familie der Eltern. Migranten wechseln in die Familie `migrant` des Zielstamms; sie wird angelegt, wenn sie fehlt.
- Eine Generation endet, wenn alle ihre Agenten tot sind. Die nächste Größe ist einstellbar, Voreinstellung 8.
- Leistung eines Stamms ist der höchste vom Prüfer bestätigte Radius seiner Agenten in dieser Generation. Stehen beide auf 0, teilen sie 50 zu 50. Sonst ist der Rohanteil `Leistung / Summe`. Liegt ein Rohanteil unter 0.20, wird er auf 0.20 gesetzt und der andere auf 0.80.
- Sitzverteilung: jeder Stamm erhält `floor(Anteil * Größe)`, die Restsitze gehen an die größten Nachkommastellen, Gleichstand an die kleinere Stamm-Id.
- `n_migrants = floor(Größe * 0.05 + 0.5)`. Die letzten so vielen Agenten der neuen Generation tauschen den Stamm, den die Sitzverteilung ihnen gab.
- Die Ansicht liest Stammbaum, Karte und Rangliste nur aus Ereignissen.
- Die voreingesehene Paarung ist Stamm `groq` mit dem Standardmodell `openai/gpt-oss-20b` und Stamm `gemini` als Gemini Free Tier. Gemini ist nur der vorgesehene zweite Stamm. Dieser Schritt legt weder Modellname noch Grenzen noch einen API-Schlüssel für Gemini fest und ruft Gemini nicht auf. Die Anteilsregel für zwei Stämme bleibt unverändert.

## Risks / Trade-offs

- [Der Schwerpunkt ist eine grobe Nische] → Die Zelldefinition ist austauschbar, die Elite-Regel nicht.
- [Nur zwei Stämme] → Eine andere Anzahl wird abgelehnt, bis eine Untergrenze dafür genannt ist.

## Open Questions

Welche Verhaltensachsen das Archiv später nutzen soll, bleibt offen. Der Default ist der Schwerpunkt. Die konkreten Gemini-Grenzen bleiben offen, bis der zweite Stamm angebunden wird.
