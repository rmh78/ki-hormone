# Proposal

## Why

Ein einzelner Agent endet bei null. Das Experiment braucht danach ein Archiv, das die gefundenen Lagen behält, und eine Abstammung aus Stamm, Familie und Agent. Der Innenzustand stirbt mit, die Leistung des Stammes bestimmt seinen Anteil an der nächsten Generation.

## What Changes

- Ein MAP-Elites-Archiv. Eine Zelle behält die Lage mit dem höchsten vom Prüfer bestätigten Radius.
- Beim Tod erbt der Nachkomme das Archiv, nicht den Innenzustand. Die Sollwerte mutieren mit 5 Prozent Streuung.
- Die Hierarchie ist Stamm, Familie, Agent. Bei zwei Stämmen ist der Anteil an der nächsten Generation proportional zur Leistung, mit einer Untergrenze von 20 Prozent und 5 Prozent Migration.
- Live sichtbar werden Stammbaum, Archivkarte und Rangliste.

## Capabilities

### New Capabilities

- `qd-archive`: Archivkarte nach Verhalten, Eliten nur nach dem Prüfer.
- `generations`: Stamm, Familie, Agent, Vererbung, Anteile und Migration.

### Modified Capabilities

- `event-stream`: Geburt, Tod, Migration, Familie, Stamm und Archivzelle werden geschrieben.
- `live-view`: Stammbaum, Archivkarte und Rangliste.

## Impact

- Mehr als zwei Stämme sind nicht spezifiziert, weil die Untergrenze nur für zwei Stämme genannt ist. Ein Lauf mit einer anderen Zahl startet nicht.
- Die vorgesehene Paarung ist Stamm Gemini mit `gemini-3.1-flash-lite` aus Schritt 2 und Stamm Groq als optionaler zweiter Anbieter. Groq wird in diesem Schritt nicht angebunden. Die Gemini-Grenzen bleiben die Platzhalter aus Schritt 2, bis sie aus AI Studio ersetzt werden.
- Der Innenzustand aus Schritt 4 wird nicht vererbt.

## Done When

Der Schritt ist fertig, wenn nach einem Tod der Nachkomme dasselbe Archiv, einen frischen Innenzustand und mutierte Sollwerte mit 5 Prozent Streuung hat, zwei Stämme die 20-Prozent-Untergrenze und 5 Prozent Migration einhalten und Stammbaum, Archivkarte und Rangliste aus den Ereignissen entstehen. Eine Archivzelle wechselt nur, wenn der Prüfer einen größeren Radius meldet.
